"""بوابة مستند الترجمة القابل للتحرير (film.wordcaps).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``wordcaps`` في القلم الحي (هبطت على main بعد ``fb2fbb1``
حتى ``37629ab``): توقيتات كلمات ASR لا تخلو من خطأ، وكلمة
دعاء مسموعة خطأ يجب أن تكون إصلاحًا في سطر واحد وإعادة
تجميع في ثوانٍ لا إعادة تفريغ كاملة. تُجمَّد التوقيتات في
مستند وسيط قابل للتحرير بمعرّفات كلمات ثابتة، وتُطبَّق
التعديلات المُعلنة (نص الكلمة و/أو توقيتها) مع تدقيق على
مستوى الحقل يسمّي كل ما تغيّر قبل/بعد، ثم يُعاد تجميع
المستند المعدَّل عبر ``word_caption_compile`` الموجودة في
الوردة ويُقاس غطاء الكلام مقابل مقاطع VAD مُعلنة — كلام لا
تغطيه ترجمة يُقاس ولا يُسقَط بصمت. البوابة تعيد اشتقاق كل
شيء من المصدر المُعلن ولا تثق بأي رقم في الحزمة المقاسة.
الفكرة والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة قياسية
فقط، بلا استيراد من القلم وبلا نسخ حرفي وبلا أي مسار مدفوع.

الفرق عن القدرات القريبة: ``film.word_caption`` تجمّع
توقيتات جاهزة إلى VTT/SRT وتبرهن الـround-trip؛
``film.caption_qa`` تفحص ملف SRT/VTT قائمًا؛
``film.lyric_anchor`` تصنع التوقيتات من نص معروف؛
``film.kinetic_text`` تحرّك الكلمات على الشاشة. هذه تضيف
الطبقة الوسيطة القابلة للتحرير: مستند بمعرّفات ثابتة +
تعديلات مُدقّقة + قياس كلام غير مغطّى قبل الشحن.

- :func:`caption_doc_build` تجميد التوقيتات في مستند
  ``caption_doc`` بمعرّفات ``w0001``... ومقاطع كلام مدمجة.
- :func:`caption_doc_apply` تطبيق تعديلات مُعلنة وإرجاع
  التدقيق والمعرّفات المتغيّرة؛ المجهول/المكرر/الفراغي/
  الكاسر للترتيب يرفع ``ValueError`` ولا يمرّ بصمت.
- :func:`caption_doc_render` بناء + تعديل + إعادة تجميع +
  قياس غطاء، بهاش sha256 على المستند والتدقيق والـVTT.
- البوابة ``wordcaps_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, measured, accepted} بست
  ضمانات: إعلان، مستند، تعديلات، غطاء، إعادة تجميع،
  ومخرج مكتمل بهاش مثبّت. الإعفاءات ``accepted`` بكود
  دقيق + سبب مكتوب؛ التحذير وحده يسحب ``wordcaps_verified``
  وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: الحرق المتحرك للترجمة على الإطار خطوة لاحقة
(downstream)، ودقة توقيتات ASR ومقاطع VAD نفسها مسؤولية
المصدر المُعلن لا هذه البوابة؛ الغطاء يُقاس من المُعلن فقط.
"""

import copy
import hashlib
import json

from .word_caption import DRIFT_MAX_S, word_caption_compile

CAPABILITY = "film.wordcaps"

WORDCAPS_GUARANTEES = (
    ("declared", "الفيلم ومصدر توقيتات الترجمة مُعلنان"),
    ("document", "المستند القابل للتحرير هو التوقيتات المُعلنة"),
    ("edits", "التدقيق يسمّي التعديلات المُعلنة بالضبط"),
    ("coverage", "الكلام مغطّى بالترجمة والفجوات محكومة"),
    ("render", "الـVTT المعاد تجميعه حرفي وانحرافه ضئيل"),
    ("output", "التجميع اكتمل وهاش المستند+التدقيق+VTT مثبّت"),
)
WORDCAPS_STATUSES = ("completed", "failed")
DOC_VERSION = 1
UNCOVERED_WARN = 0.03
UNCOVERED_MAX = 0.10
EDITED_WARN = 0.25
GAP_TOLERANCE_S = 0.15


def _round6(value):
    return round(float(value), 6)


def _span(item):
    if isinstance(item, dict):
        return float(item.get("start_s")), float(item.get("end_s"))
    start, end = item
    return float(start), float(end)


def _merge(spans):
    merged = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def caption_doc_build(word_timings, speech_segments=()):
    """جمّد توقيتات الكلمات في مستند ترجمة قابل للتحرير.

    ``word_timings`` عناصر ``(word, start_s, end_s)`` أو
    قواميس ``{word, start_s, end_s}``؛ ``speech_segments``
    مقاطع VAD ``(start_s, end_s)`` أو قواميس. كل كلمة تأخذ
    معرّفًا ثابتًا (``w0001``...) فيسمّي إصلاح الخطأ كلمة
    واحدة بالضبط. التوقيتات مرتبة غير متداخلة، ومقاطع
    الكلام تُفرز وتُدمج. المستند بيانات JSON صريحة — هو
    الملف الوسيط القابل للتحرير نفسه.
    """
    words = []
    for item in word_timings or []:
        if isinstance(item, dict):
            word = str(item.get("word", "") or "").strip()
            start, end = _span(item)
        else:
            word, start, end = item
            word = str(word).strip()
            start, end = float(start), float(end)
        if not word or start < 0 or end <= start:
            raise ValueError("each word needs text and 0<=start<end")
        if words and start < words[-1]["end_s"]:
            raise ValueError(
                "word timings must be ordered, non-overlapping")
        words.append({"id": "w%04d" % (len(words) + 1),
                      "word": word,
                      "start_s": _round6(start),
                      "end_s": _round6(end)})
    if not words:
        raise ValueError("caption document needs >=1 word")
    spans = []
    for seg in speech_segments or []:
        start, end = _span(seg)
        if start < 0 or end <= start:
            raise ValueError("speech segments need 0<=start<end")
        spans.append([_round6(start), _round6(end)])
    return {"kind": "caption_doc", "version": DOC_VERSION,
            "words": words,
            "speech_segments": [
                {"start_s": s, "end_s": e}
                for s, e in _merge(spans)]}


def caption_doc_apply(doc, edits):
    """طبّق تعديلات مُعلنة على مستند ترجمة.

    كل تعديل ``{"id", "word"?/"start_s"?/"end_s"?}`` يسمّي
    معرّف كلمة ثابتًا واحدًا. يعيد ``{"doc", "audit",
    "changed_ids", "unchanged_count"}`` والتدقيق يسمّي كل
    حقل تغيّر فعلًا قبل/بعد. المعرّف المجهول أو المكرر،
    والكلمة الفارغة، والتعديل الفراغي، وكسر ترتيب الكلمات
    كلها ترفع ``ValueError`` — تعديل صامت خطأ ترجمة.
    المستند المدخل لا يُمسّ أبدًا.
    """
    if not isinstance(doc, dict) or doc.get("kind") != "caption_doc":
        raise ValueError("not a caption_doc document")
    new = copy.deepcopy(doc)
    by_id = {w["id"]: w for w in new.get("words", [])}
    audit, changed, seen = [], [], set()
    for edit in edits or []:
        edit = edit if isinstance(edit, dict) else {}
        wid = edit.get("id")
        if wid not in by_id:
            raise ValueError("unknown word id %r" % (wid,))
        if wid in seen:
            raise ValueError("duplicate edit for %r" % (wid,))
        seen.add(wid)
        target = by_id[wid]
        touched = False
        for field_name in ("word", "start_s", "end_s"):
            if field_name not in edit:
                continue
            after = edit[field_name]
            if field_name == "word":
                after = str(after or "").strip()
                if not after:
                    raise ValueError(
                        "edited word %r is empty" % (wid,))
            else:
                after = _round6(after)
            if after != target[field_name]:
                audit.append({"id": wid, "field": field_name,
                              "before": target[field_name],
                              "after": after})
                target[field_name] = after
                touched = True
        if not touched:
            raise ValueError("edit for %r changes nothing" % (wid,))
        changed.append(wid)
    words = new.get("words", [])
    for prev, cur in zip(words, words[1:]):
        if cur["start_s"] < prev["end_s"]:
            raise ValueError(
                "edits break word order at %r" % (cur["id"],))
    for w in words:
        if w["start_s"] < 0 or w["end_s"] <= w["start_s"]:
            raise ValueError(
                "edited word %r has bad timing" % (w["id"],))
    return {"doc": new, "audit": audit, "changed_ids": changed,
            "unchanged_count": len(words) - len(changed)}


def _measure_coverage(doc):
    """غطاء الكلام في مستند: اتحادات فترات — كلام مغطّى،
    مقاطع غير مغطّاة (كلام بلا كلمة)، وترجمة خارج الكلام.
    فجوات التنفّس بين الكلمات ليست ترجمة مفقودة: لا يُحسب
    غير مغطّى إلا مقطع أطول من ``GAP_TOLERANCE_S``."""
    word_union = _merge([(w["start_s"], w["end_s"])
                          for w in doc.get("words", [])])
    speech_union = _merge([(s["start_s"], s["end_s"])
                            for s in doc.get("speech_segments", [])])
    covered = 0.0
    for ss, se in speech_union:
        for ws, we in word_union:
            covered += max(0.0, min(se, we) - max(ss, ws))
    speech_total = sum(e - s for s, e in speech_union)
    word_total = sum(e - s for s, e in word_union)
    uncovered_spans = []
    for ss, se in speech_union:
        cursor = ss
        for ws, we in word_union:
            if we <= cursor or ws >= se:
                continue
            if ws > cursor:
                uncovered_spans.append(
                    [round(cursor, 6), round(min(ws, se), 6)])
            cursor = max(cursor, we)
        if cursor < se:
            uncovered_spans.append([round(cursor, 6), round(se, 6)])
    uncovered = sum(e - s for s, e in uncovered_spans
                    if e - s > GAP_TOLERANCE_S)
    return {"speech_total_s": round(speech_total, 6),
            "covered_s": round(covered, 6),
            "gap_tolerance_s": GAP_TOLERANCE_S,
            "uncovered_s": round(uncovered, 6),
            "uncovered_ratio": round(uncovered / speech_total, 6)
            if speech_total else 0.0,
            "uncovered_spans": uncovered_spans,
            "max_uncovered_span_s": round(max(
                (e - s for s, e in uncovered_spans), default=0.0), 6),
            "outside_speech_s": round(word_total - covered, 6)}


def caption_doc_render(word_timings, speech_segments=(), edits=()):
    """ابنِ وعدّل وأعد تجميع مستند ترجمة في نداء واحد.

    مسار الإنتاج: تجميد التوقيتات، تطبيق تعديلات الخطأ/
    التوقيت المُعلنة، إعادة التجميع عبر
    ``word_caption_compile`` (VTT مؤقّت الكلمات + SRT،
    انحراف مقاس) وقياس غطاء الكلام. يعيد المستند المعدَّل
    والتدقيق والـVTT/SRT والغطاء، بهاش sha256 على المستند
    القانوني + التدقيق + الـVTT — عدّل كلمة واحدة، أعد
    التجميع في ثوانٍ، وبرهن أن لا شيء آخر تحرّك.
    """
    built = caption_doc_build(word_timings, speech_segments)
    applied = caption_doc_apply(built, edits)
    doc = applied["doc"]
    compiled = word_caption_compile(
        [(w["word"], w["start_s"], w["end_s"]) for w in doc["words"]])
    canonical = json.dumps(
        {"doc": doc, "audit": applied["audit"],
         "vtt": compiled["vtt"]},
        ensure_ascii=False, sort_keys=True)
    return {"status": compiled["status"], "doc": doc,
            "audit": applied["audit"],
            "changed_ids": applied["changed_ids"],
            "unchanged_count": applied["unchanged_count"],
            "word_count": compiled["word_count"],
            "cue_count": compiled["cue_count"],
            "max_drift_s": compiled["max_drift_s"],
            "verbatim": compiled["verbatim"],
            "vtt": compiled["vtt"], "srt": compiled["srt"],
            "coverage": _measure_coverage(doc),
            "sha256": hashlib.sha256(
                canonical.encode("utf-8")).hexdigest()}


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    coverage = measured.get("coverage")
    coverage = coverage if isinstance(coverage, dict) else {}
    facts = {"word_count": measured.get("word_count"),
             "changed_ids": measured.get("changed_ids"),
             "unchanged_count": measured.get("unchanged_count"),
             "uncovered_s": coverage.get("uncovered_s"),
             "uncovered_ratio": coverage.get("uncovered_ratio"),
             "max_uncovered_span_s":
                 coverage.get("max_uncovered_span_s"),
             "outside_speech_s": coverage.get("outside_speech_s"),
             "max_drift_s": measured.get("max_drift_s"),
             "verbatim": measured.get("verbatim"),
             "sha256": measured.get("sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("wordcaps-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("timings", "") or "").strip():
        add("wordcaps-source-undeclared", "error",
            "caption timing source not declared",
            "declare source.timings", "declared")
        complete = False
    expected = None
    try:
        expected = caption_doc_render(
            source.get("word_timings") or [],
            source.get("speech_segments") or (),
            source.get("edits") or ())
    except (ValueError, TypeError, KeyError) as exc:
        add("wordcaps-document-bad", "error",
            "declared timings/edits do not build: %s" % (exc,),
            "declare ordered timings and valid edits", "document")
        complete = False
    if expected is not None:
        if measured.get("doc") != expected["doc"]:
            add("wordcaps-document-bad", "error",
                "shipped document is not the declared timings "
                "with the declared edits applied",
                "ship caption_doc_render(...) verbatim", "document")
        if (measured.get("audit") != expected["audit"]
                or measured.get("changed_ids")
                != expected["changed_ids"]):
            add("wordcaps-edits-bad", "error",
                "audit does not list exactly the declared edits",
                "every edit audited, nothing silent", "edits")
        words = expected["word_count"] or 1
        if len(expected["changed_ids"]) / words > EDITED_WARN:
            add("wordcaps-many-edits", "warning",
                "%d of %d words edited by hand"
                % (len(expected["changed_ids"]), words),
                "heavy hand-editing means re-transcribe", "edits")
        if coverage != expected["coverage"]:
            add("wordcaps-coverage-bad", "error",
                "coverage numbers are not the measured speech "
                "coverage", "measure, do not claim, coverage",
                "coverage")
        ratio = expected["coverage"]["uncovered_ratio"]
        if expected["coverage"]["speech_total_s"] <= 0:
            add("wordcaps-no-speech", "error",
                "no speech segments declared, coverage unprovable",
                "declare VAD speech segments", "coverage")
            complete = False
        elif ratio > UNCOVERED_MAX:
            add("wordcaps-speech-uncovered", "error",
                "%.1f%% of speech has no caption (max %.0f%%)"
                % (100 * ratio, 100 * UNCOVERED_MAX),
                "caption the missing speech or cut it", "coverage")
        elif ratio > UNCOVERED_WARN:
            add("wordcaps-speech-gap", "warning",
                "%.1f%% of speech has no caption" % (100 * ratio,),
                "check the uncovered spans", "coverage")
        if (measured.get("vtt") != expected["vtt"]
                or measured.get("max_drift_s")
                != expected["max_drift_s"]
                or measured.get("verbatim") is not True
                or (isinstance(measured.get("max_drift_s"),
                               (int, float))
                    and measured["max_drift_s"] > DRIFT_MAX_S)):
            add("wordcaps-render-bad", "error",
                "recompiled VTT is not verbatim/drift-free",
                "ship the recompiled VTT verbatim", "render")
        if measured.get("sha256") != expected["sha256"]:
            add("wordcaps-sha-mismatch", "error",
                "sha256 does not pin document+audit+VTT",
                "pin the exact shipped bundle", "output")
            complete = False
    status = measured.get("status")
    if status not in WORDCAPS_STATUSES:
        add("wordcaps-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("wordcaps-output-failed", "error",
            "the caption render failed",
            "fix the render before shipping", "output")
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
                "code": "wordcaps-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no reason"
                           % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "wordcaps-accept-unknown-code",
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
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("wordcaps bundle must be a dict")
    film = bundle.get("film") if isinstance(
        bundle.get("film"), dict) else {}
    source = bundle.get("source") if isinstance(
        bundle.get("source"), dict) else {}
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": {"timings": source.get("timings"),
                       "word_timings": source.get("word_timings"),
                       "speech_segments":
                           source.get("speech_segments"),
                       "edits": source.get("edits")},
            "measured": dict(bundle.get("measured") or {}),
            "accepted": accepted}


def wordcaps_plan(bundle):
    """خطّط بوابة wordcaps. ``bundle`` هو ``{"film": {"name"},
    "source": {"timings", "word_timings", "speech_segments",
    "edits"}, "measured": <مخرج caption_doc_render>,
    "accepted": [...]}``. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا (مستند/تدقيق/غطاء/VTT معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "wordcaps", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "wordcaps_ready": errors == 0 and complete and verified,
        "complete": complete, "wordcaps_verified": verified,
        "facts": facts})
    return normalised


def wordcaps_check(plan):
    """تحقق من قاموس :func:`wordcaps_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) or plan.get("kind") != "wordcaps":
        raise ValueError("not a wordcaps_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "wordcaps_ready": errors == 0 and complete and verified,
            "complete": complete, "wordcaps_verified": verified,
            "facts": facts, "coverage": wordcaps_coverage()}


def wordcaps_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل ترجمة واحد."""
    result = wordcaps_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = wordcaps_text(plan)
    return result


def wordcaps_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = wordcaps_check(plan)
    lines = ["wordcaps: %d error(s), %d warning(s), "
             "wordcaps_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["wordcaps_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def wordcaps_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    vad_gate تجد الكلام، caption_doc_build تجمّد الوسيط
    القابل للتحرير، caption_doc_apply تدقّق التعديلات،
    word_caption_compile تعيد التجميع، وهذه البوابة تحكم
    على الغطاء والأمانة."""
    pipeline = [
        ("declared", "covered", "الفيلم ومصدر التوقيتات مُعلنان"),
        ("document", "covered", "وسيط قابل للتحرير بمعرّفات ثابتة"),
        ("edits", "covered", "تدقيق على مستوى الحقل، لا صمت"),
        ("coverage", "covered", "كلام غير مغطّى مقاس مقابل VAD"),
        ("render", "covered", "VTT معاد تجميعه حرفيًا، انحراف ضئيل"),
        ("output", "covered", "هاش المستند+التدقيق+VTT مثبّت"),
        ("burn-in", "new", "الحرق المتحرك يبقى خطوة لاحقة"),
    ]
    return {"total": len(WORDCAPS_GUARANTEES),
            "enforced": len(WORDCAPS_GUARANTEES),
            "guarantees": [g[0] for g in WORDCAPS_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words[]/word_timings[], speech_segments?,
    edits?, film, source} فيُبنى المستند ويُعدَّل ويُعاد تجميعه
    هنا (mode: "render")؛ بلا قياس وبلا كلمات تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("wordcaps needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        timings = bundle.get("word_timings") or bundle.get("words")
        if not isinstance(timings, list) or not timings:
            raise ValueError("wordcaps needs measured, or words")
        source = dict(bundle.get("source") or {})
        source.setdefault("word_timings", timings)
        source.setdefault("speech_segments",
                          bundle.get("speech_segments") or ())
        source.setdefault("edits", bundle.get("edits") or ())
        bundle["source"] = source
        bundle["measured"] = caption_doc_render(
            source["word_timings"], source["speech_segments"],
            source["edits"])
        mode = "render"
    report = wordcaps_report(wordcaps_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "render":
        report["doc"] = bundle["measured"]["doc"]
        report["audit"] = bundle["measured"]["audit"]
        report["vtt"] = bundle["measured"]["vtt"]
        report["srt"] = bundle["measured"]["srt"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مستند الترجمة القابل للتحرير: جمّد توقيتات كلمات "
        "ASR في مستند بمعرّفات ثابتة، وطبّق تعديلات الخطأ/التوقيت "
        "المُعلنة بتدقيق على مستوى الحقل، وأعد التجميع إلى VTT/SRT "
        "وقس غطاء الكلام مقابل مقاطع VAD بهاش مثبّت — بخلاف "
        "word_caption التي تجمّع فقط، هذه تجعل الإصلاح سطرًا "
        "واحدًا مبرهنًا لا إعادة تفريغ",
        "film{name}, source{timings, word_timings, "
        "speech_segments, edits}, measured? | words[] + "
        "speech_segments? + edits?, accepted?"),
}
