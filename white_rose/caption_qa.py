"""بوابة جودة ملف الترجمة/الكلمات قبل الشحن (film.caption_qa).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``caption_qa_*`` في القلم الحي (هبطت على main حتى ``022c294``):
كلمات الدعاء/الأغنية على الشاشة هي كلمات المالك نفسها، لكن
ملف ``.srt``/``.vtt`` المشحون نفسه لم يكن يُثبَت — إشارات قد
تتداخل، أو تومض أسرع من القراءة، أو تتجاوز نهاية الفيلم، أو
تختلف بهدوء عن النص المنطوق. الفكرة والعتبات مدروسة؛ الكود
هنا من الصفر بمكتبة قياسية فقط، بلا استيراد من القلم وبلا
نسخ حرفي. ما يضيفه عن ``caption_import`` (استيراد SRT صارم
وتقدير توقيت كلمات) و``burn_captions`` (ضبط ASS): حكم شحن
على الملف نفسه ضد الفيلم والنص المنطوق الدقيق.

- :func:`caption_qa_parse` يقرأ نص SRT/WebVTT الحقيقي إلى
  إشارات مقاسة {id, start, end, lines, text}؛ الأسطر المعطوبة
  تُسجَّل في ``parse_errors`` ولا تُسقَط بصمت، واختلاف الترويسة
  عن الصيغة المعلنة خطأ قراءة.
- البوابة ``caption_qa_plan/check/report/text/coverage`` تحكم
  على الحزمة {film, source, transcript, measured, accepted}
  بست ضمانات: إعلان الفيلم والمصدر، توقيت مرتب غير متداخل
  داخل الفيلم، سرعة قراءة ومدد إنسانية، تخطيط بسطرين كحد
  أقصى وطول سطر محدود، نص حرفي مقابل المنطوق، واكتمال
  القراءة بلا أخطاء. الإعفاءات ``accepted`` بكود دقيق + سبب
  مكتوب؛ التحذير وحده يسحب ``caption_qa_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي منه.
"""

import re

CAPABILITY = "film.caption_qa"

CAPTION_QA_GUARANTEES = (
    ("declared", "الفيلم ومصدر الترجمة مُعلنان بالاسم والمدة والصيغة والمسار"),
    ("timing", "الإشارات مرتبة غير متداخلة وداخل مدة الفيلم"),
    ("reading", "سرعة القراءة ومدد الإشارات إنسانية"),
    ("layout", "سطران كحد أقصى وطول السطر محدود ولا أشكال عرض"),
    ("verbatim", "نص الإشارات يطابق النص المنطوق حرفيًا"),
    ("output", "القراءة اكتملت بلا أخطاء قراءة"),
)
CAPTION_QA_STATUSES = ("completed", "failed")
CAPTION_QA_FORMATS = ("srt", "vtt")
# عتبات مدروسة من بوابة القلم (caption-qa/subtitle-validator):
CPS_WARN = 17.0          # حرف/ثانية: فوقها تحذير
CPS_MAX = 20.0           # حرف/ثانية: فوقها خطأ
LINE_WARN = 36           # حرف في السطر: فوقها تحذير
LINE_MAX = 42            # حرف في السطر: فوقها خطأ
MIN_CUE_S = 0.6          # أقصر مدة إشارة مقبولة
SHORT_WARN_S = 1.0
LONG_WARN_S = 7.0
MAX_CUE_S = 10.0
GAP_WARN_S = 0.08        # فجوة أصغر من ذلك تومض
FILM_END_TOLERANCE_S = 0.05

_TIMING_RE = re.compile(
    r"^\s*(\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}|\d{1,2}:\d{2}[.,]\d{1,3})"
    r"\s+-->\s+"
    r"(\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}|\d{1,2}:\d{2}[.,]\d{1,3})")


def _seconds(token):
    """«HH:MM:SS,mmm» أو «MM:SS.mmm» إلى ثوانٍ float."""
    parts = token.strip().replace(",", ".").split(":")
    if len(parts) == 3:
        hours, minutes, secs = parts
    elif len(parts) == 2:
        hours, minutes, secs = "0", parts[0], parts[1]
    else:
        raise ValueError("bad timestamp %r" % token)
    return int(hours) * 3600 + int(minutes) * 60 + float(secs)


def caption_qa_parse(text, fmt=None):
    """اقرأ نص SRT/WebVTT حقيقيًا إلى إشارات مقاسة.

    يعيد {status, format, cues, parse_errors} وكل إشارة
    {id, start, end, lines, text} بالثواني. كتل NOTE/STYLE/
    REGION في WebVTT تُتخطى؛ أي كتلة بلا سطر توقيت أو بتوقيت
    معطوب تُسجَّل خطأ قراءة ولا تختفي بصمت."""
    raw = str(text or "").lstrip("﻿")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    detected = "vtt" if raw.lstrip().startswith("WEBVTT") else "srt"
    declared = str(fmt or detected).lower()
    errors = []
    if declared not in CAPTION_QA_FORMATS:
        errors.append("unknown format %r" % declared)
        declared = detected
    if declared != detected:
        errors.append("declared %s but content looks %s"
                      % (declared, detected))
    cues = []
    for block in re.split(r"\n[ \t]*\n", raw):
        lines = [ln.rstrip() for ln in block.split("\n")]
        lines = [ln for ln in lines if ln.strip()]
        if not lines:
            continue
        if lines[0].startswith("WEBVTT"):
            lines = lines[1:]
            if not lines:
                continue
        if lines[0].startswith(("NOTE", "STYLE", "REGION")):
            continue
        timing_at = next(
            (i for i, ln in enumerate(lines[:2]) if "-->" in ln),
            None)
        if timing_at is None:
            errors.append("block without timing: %r" % lines[0][:40])
            continue
        match = _TIMING_RE.match(lines[timing_at])
        if not match:
            errors.append("bad timing line: %r"
                          % lines[timing_at][:60])
            continue
        cue_id = (lines[0].strip() if timing_at == 1
                  else str(len(cues) + 1))
        body = lines[timing_at + 1:]
        cues.append({
            "id": cue_id,
            "start": round(_seconds(match.group(1)), 3),
            "end": round(_seconds(match.group(2)), 3),
            "lines": body,
            "text": " ".join(body),
        })
    return {"status": "completed", "format": declared,
            "cues": cues, "parse_errors": errors}


def _squash(text):
    return " ".join(str(text or "").split())


def _num(value, default=0.0):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    return float(value)


def _raw_findings(bundle):
    """(findings, complete, verified, facts) قبل الإعفاءات."""
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    transcript = bundle.get("transcript") if isinstance(bundle, dict) else ""
    measured = bundle.get("measured") if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    cues = measured.get("cues")
    cues = [c for c in cues if isinstance(c, dict)] \
        if isinstance(cues, list) else []
    parse_errors = measured.get("parse_errors")
    parse_errors = parse_errors if isinstance(parse_errors, list) else []
    duration = _num(film.get("duration_s"))

    cps_rows = []
    for cue in cues:
        span = _num(cue.get("end")) - _num(cue.get("start"))
        chars = len(str(cue.get("text", "")).replace(" ", ""))
        cps_rows.append(round(chars / span, 2) if span > 0 else 0.0)
    facts = {
        "format": measured.get("format"),
        "cue_count": len(cues),
        "parse_errors": len(parse_errors),
        "max_cps": max(cps_rows) if cps_rows else 0.0,
        "mean_cps": (round(sum(cps_rows) / len(cps_rows), 2)
                     if cps_rows else 0.0),
        "first_start": cues[0].get("start") if cues else None,
        "last_end": cues[-1].get("end") if cues else None,
        "film_duration_s": duration or None,
    }

    complete = True
    if not str(film.get("name", "") or "").strip() or duration <= 0:
        add("caption-qa-film-undeclared", "error",
            "film name/duration not declared",
            "declare film.name and film.duration_s", "declared")
        complete = False
    declared_fmt = str(source.get("format", "") or "").lower()
    if (declared_fmt not in CAPTION_QA_FORMATS
            or not str(source.get("path", "") or "").strip()):
        add("caption-qa-source-undeclared", "error",
            "caption source format/path not declared",
            "declare source.format (srt/vtt) and source.path",
            "declared")
        complete = False
    elif measured.get("format") not in (None, declared_fmt):
        add("caption-qa-format-mismatch", "error",
            "declared %s, parsed %s"
            % (declared_fmt, measured.get("format")),
            "ship the format you declared", "declared")
    if not cues:
        add("caption-qa-no-cues", "error", "no cues parsed",
            "parse a real caption file", "timing")
        complete = False

    prev = None
    for i, cue in enumerate(cues):
        start, end = _num(cue.get("start")), _num(cue.get("end"))
        span = end - start
        label = "cue %s" % cue.get("id", i + 1)
        if end <= start:
            add("caption-qa-cue-inverted", "error",
                "%s ends at/before its start" % label,
                "end must follow start", "timing")
        if prev is not None and start < prev[1]:
            add("caption-qa-cue-overlap", "error",
                "%s starts %.3fs before previous cue ends"
                % (label, prev[1] - start),
                "cues must not overlap", "timing")
        elif prev is not None and start - prev[1] < GAP_WARN_S:
            add("caption-qa-gap-flash", "warning",
                "%s follows previous cue after only %.3fs"
                % (label, start - prev[1]),
                "leave a visible gap between cues", "timing")
        if prev is not None and start < prev[0]:
            add("caption-qa-cue-unordered", "error",
                "%s is out of start order" % label,
                "sort cues by start", "timing")
        if duration > 0 and end > duration + FILM_END_TOLERANCE_S:
            add("caption-qa-past-film-end", "error",
                "%s ends %.2fs, past film end %.2fs"
                % (label, end, duration),
                "retime captions inside the film", "timing")
        if 0 < span < MIN_CUE_S:
            add("caption-qa-cue-too-short", "error",
                "%s shows only %.2fs" % (label, span),
                "hold each cue at least %.1fs" % MIN_CUE_S, "reading")
        elif 0 < span < SHORT_WARN_S:
            add("caption-qa-cue-short", "warning",
                "%s shows only %.2fs" % (label, span),
                "prefer at least %.1fs per cue" % SHORT_WARN_S,
                "reading")
        if span > MAX_CUE_S:
            add("caption-qa-cue-too-long", "error",
                "%s holds %.2fs" % (label, span),
                "split cues longer than %.0fs" % MAX_CUE_S, "reading")
        elif span > LONG_WARN_S:
            add("caption-qa-cue-long", "warning",
                "%s holds %.2fs" % (label, span),
                "prefer splitting past %.0fs" % LONG_WARN_S, "reading")
        cps = cps_rows[i]
        if cps > CPS_MAX:
            add("caption-qa-reading-too-fast", "error",
                "%s reads at %.1f chars/s (max %.0f)"
                % (label, cps, CPS_MAX),
                "give the words more time or fewer chars", "reading")
        elif cps > CPS_WARN:
            add("caption-qa-reading-fast", "warning",
                "%s reads at %.1f chars/s" % (label, cps),
                "dua/lyric captions read best under %.0f cps"
                % CPS_WARN, "reading")
        lines = cue.get("lines")
        lines = lines if isinstance(lines, list) else []
        if len(lines) > 2:
            add("caption-qa-too-many-lines", "error",
                "%s has %d lines" % (label, len(lines)),
                "at most two lines per cue", "layout")
        for ln in lines:
            if len(str(ln)) > LINE_MAX:
                add("caption-qa-line-too-long", "error",
                    "%s line is %d chars (max %d)"
                    % (label, len(str(ln)), LINE_MAX),
                    "break the line", "layout")
            elif len(str(ln)) > LINE_WARN:
                add("caption-qa-line-long", "warning",
                    "%s line is %d chars" % (label, len(str(ln))),
                    "prefer lines under %d chars" % LINE_WARN, "layout")
        pres = sorted({ord(c) for c in str(cue.get("text", ""))
                       if 0xFB50 <= ord(c) <= 0xFDFF
                       or 0xFE70 <= ord(c) <= 0xFEFF})
        if pres:
            add("caption-qa-presentation-forms", "error",
                "%s uses presentation-form codepoints: %s"
                % (label, ", ".join("U+%04X" % cp
                                    for cp in pres[:6])),
                "store logical-order Arabic", "layout")
        prev = (start, end)

    joined = _squash(" ".join(str(c.get("text", "")) for c in cues))
    expected = _squash(transcript)
    if not expected:
        add("caption-qa-no-transcript", "error",
            "no transcript declared to verify against",
            "declare the exact spoken transcript", "verbatim")
        complete = False
    elif cues and joined != expected:
        add("caption-qa-not-verbatim", "error",
            "cue text differs from transcript (%d vs %d chars)"
            % (len(joined), len(expected)),
            "captions must carry the words verbatim", "verbatim")
    if parse_errors:
        add("caption-qa-parse-errors", "error",
            "%d parse error(s): %s"
            % (len(parse_errors),
               "; ".join(str(e) for e in parse_errors[:3])),
            "fix the caption file syntax", "output")
    status = measured.get("status")
    if status not in CAPTION_QA_STATUSES:
        add("caption-qa-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("caption-qa-output-failed", "error",
            "the caption QA job failed",
            "fix the parse before shipping", "output")

    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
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
                "code": "caption-qa-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no reason"
                           % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "caption-qa-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    return [f for f in raw if f["code"] not in waived] + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("caption QA bundle must be a dict")
    film = bundle.get("film") if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"), "reason": a.get("reason")})
    return {"film": {"name": film.get("name"),
                     "duration_s": film.get("duration_s")},
            "source": {"format": source.get("format"),
                       "path": source.get("path")},
            "transcript": bundle.get("transcript") or "",
            "measured": bundle.get("measured") or {},
            "accepted": accepted}


def caption_qa_plan(bundle):
    """خطط بوابة جودة الترجمة لملف واحد.

    ``bundle`` هو {film{name,duration_s}, source{format,path},
    transcript: النص المنطوق الدقيق, measured: ناتج
    caption_qa_parse, accepted:[...]}. الجاهزية
    ``caption_qa_ready`` تحتاج صفر أخطاء واكتمالًا وتحققًا
    (حرفية، قراءة إنسانية، قراءة نظيفة) معًا."""
    plan = _normalise(bundle)
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    plan.update({
        "kind": "caption_qa", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "caption_qa_ready": errors == 0 and complete and verified,
        "complete": complete,
        "caption_qa_verified": verified,
        "facts": facts})
    return plan


def caption_qa_check(plan):
    """تحقق من dict خطة؛ الملاحظات تُشتق من جديد ولا تُوثق."""
    if not isinstance(plan, dict) or plan.get("kind") != "caption_qa":
        raise ValueError("not a caption_qa_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "caption_qa_ready": errors == 0 and complete and verified,
            "complete": complete,
            "caption_qa_verified": verified,
            "facts": facts,
            "coverage": caption_qa_coverage()}


def caption_qa_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل جودة ترجمة واحد."""
    result = caption_qa_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = caption_qa_text(plan)
    return result


def caption_qa_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    result = caption_qa_check(plan)
    lines = ["caption_qa: %d error(s), %d warning(s), "
             "caption_qa_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["caption_qa_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    lines += ["[%s] %s" % (f["code"], f["message"])
              for f in result["findings"]]
    return "\n".join(lines)


def caption_qa_coverage():
    """الضمانات الست كلها مُنفَّذة، مع تغطية خط إنتاج صادقة:
    القراءة تقيس الملف الحقيقي والبوابة تحكم ضد المنطوق،
    وحرق الترجمة في الصورة شغل العارض."""
    pipeline = [
        ("declared", "covered", "الفيلم والمصدر مُعلنان"),
        ("timing", "covered", "الترتيب والتداخل ونهاية الفيلم محكوم عليها"),
        ("reading", "covered", "حرف/ثانية والمدد مقاسة"),
        ("layout", "covered", "الأسطر وطولها محدودة"),
        ("verbatim", "covered", "مطابقة حرفية للنص المنطوق"),
        ("output", "covered", "أخطاء القراءة واكتمال المهمة"),
        ("parse", "covered", "caption_qa_parse يقرأ srt/vtt"),
        ("render", "new", "حرق الترجمة شغل العارض"),
    ]
    return {"total": len(CAPTION_QA_GUARANTEES),
            "enforced": len(CAPTION_QA_GUARANTEES),
            "guarantees": [g[0] for g in CAPTION_QA_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {caption_text|caption_path, transcript,
    film, source?} فيُقرأ الملف الحقيقي هنا (mode: "parse")؛
    بلا قياس وبلا نص تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("caption_qa needs a dict payload")
    bundle = dict(payload)
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        text = bundle.get("caption_text") or bundle.get("srt_text") \
            or bundle.get("vtt_text")
        path = str(bundle.get("caption_path") or "").strip()
        if text is None and path:
            with open(path, encoding="utf-8-sig") as fh:
                text = fh.read()
        if text is None:
            raise ValueError(
                "caption_qa needs measured, caption_text or caption_path")
        fmt = source.get("format") or bundle.get("format")
        bundle["measured"] = caption_qa_parse(text, fmt)
        if not str(source.get("format") or "").strip():
            source = dict(source, format=bundle["measured"]["format"])
        if not str(source.get("path") or "").strip():
            source = dict(source, path=path or "inline-caption-text")
        bundle["source"] = source
        mode = "parse"
    report = caption_qa_report(caption_qa_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة جودة ملف الترجمة قبل الشحن: اقرأ SRT/WebVTT الحقيقي "
        "واحكم على الإعلان والتوقيت وسرعة القراءة والتخطيط والحرفية "
        "مقابل النص المنطوق واكتمال القراءة",
        "transcript, film{name,duration_s}, source{format,path}?, "
        "measured? | caption_text? | caption_path?, accepted?"),
}
