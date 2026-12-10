"""بوابة التشكيل المبوَّب بالثقة (film.diactag).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``diactag`` في القلم الحي (هبطت على main بعد ``90d1663``
حتى ``90189f7``): نموذج تشكيل يقترح كلمة مشكولة وثقة
لكل كلمة، وشحن كل مقترح أعمى يضع حركات خاطئة على
الشاشة وشحن لا شيء يهدر النموذج. هنا لا يُطبَّق مقترح
إلا إذا بلغت ثقته عتبة معلنة، والكلمة التي شكّلها
المالك بيده لا تُمسّ أبدًا (المقترح يُدقَّق كمُهمَل)،
ومقترح يعيد كتابة الحروف نفسها مرفوض (الحروف الأساسية
تطابق بعد تجريد العلامات)، وأكوام العلامات غير
القياسية مرفوضة (شدة أولًا ثم حركة واحدة لكل حرف)،
وتحت العتبة امتناع: تبقى الكلمة عارية وتذهب لقائمة
مراجعة بشرية بدل التخمين. الفواصل البيضاء محفوظة
بايتًا ببايت. الفكرة والعتبات مدروسة من مرجع القلم
(نموذج diactag-2.0 عنده نموذج فقط بلا كود منسوخ
وأوزانه مستبعدة — المقترحات مدخل معلن)؛ الكود هنا من
الصفر بمكتبة قياسية فقط، بلا استيراد من القلم وبلا
نسخ حرفي.

الفرق عن القدرات القريبة: ``film.phoneme_timing``
تنتج الصورة المنطوقة من نص مشكول، و``film.arabic_spell``
تحكم على الإملاء، و``text.arabic_fold`` تبحث متسامحة
مع التشكيل. هذه تقرر أي مقترحات تشكيل آلية يجوز أن
تصل الشاشة أصلًا وتحكم على المشحون.

- :func:`tashkeel_gate_apply` التطبيق نفسه: قرار لكل
  كلمة (hand/applied/abstained/rejected-*) ومجاميع
  وقائمة مراجعة وهاش ``sha256`` يثبّت النص+العتبة+كل
  قرار.
- البوابة ``diactag_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, text, proposals,
  threshold, measured, status, accepted} بست ضمانات:
  إعلان، تطبيق فوق العتبة فقط، كلمات اليد لا تُكتب
  فوقها، حروف حرفية وعلامات قياسية، امتناع مسقوف
  لقائمة مراجعة، ومخرج معاد اشتقاقه بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``diactag_verified`` وبالتالي الجاهزية،
  حتى لو أُعفي.

حد صريح: إنتاج المقترحات (النموذج نفسه) يبقى خارج
الوردة ولا يُخترع هنا؛ والكلمة الممتنعة تحتاج عينًا
بشرية، لا تخمينًا أرخص.
"""

import hashlib
import json
import re

CAPABILITY = "film.diactag"

DIACTAG_GUARANTEES = (
    ("declared", "الفيلم والمصدر والنص والمقترحات معلنة"),
    ("gated", "لا يُطبَّق إلا مقترح بلغ العتبة"),
    ("hand", "كلمات اليد المشكولة لا تُكتب فوقها أبدًا"),
    ("letters", "الحروف حرفية والعلامات قياسية"),
    ("abstain", "الثقة المنخفضة تمتنع لقائمة مراجعة"),
    ("output", "المخرج معاد اشتقاقه والهاش مثبّت"),
)
DIACTAG_STATUSES = ("completed", "failed")
DIACTAG_THRESHOLD_DEFAULT = 0.85
DIACTAG_THRESHOLD_MIN = 0.70
DIACTAG_ABSTAIN_WARN = 0.25
DIACTAG_ABSTAIN_MAX = 0.50

_SHADDA = "ّ"
_VOWELS = frozenset("ًٌٍَُِْٰ")
_OTHER = frozenset("ٕٓٔ")
_MARKS = _VOWELS | _OTHER | {_SHADDA}


def _bare(word):
    return "".join(ch for ch in word if ch not in _MARKS)


def _stack_ok(word):
    """أكوام قياسية: كل علامة على حرف أساسي، الشدة قبل
    حركتها، وبحد أقصى شدة وحركة وعلامة مد/همزة واحدة
    لكل حرف."""
    base_seen = False
    counts = {"shadda": 0, "vowel": 0, "other": 0}
    for ch in word:
        if ch not in _MARKS:
            base_seen = True
            counts = dict.fromkeys(counts, 0)
            continue
        if not base_seen:
            return False
        kind = ("shadda" if ch == _SHADDA else
                "vowel" if ch in _VOWELS else "other")
        counts[kind] += 1
        if counts[kind] > 1:
            return False
        if kind == "shadda" and counts["vowel"]:
            return False
    return True


def _proposals(proposals, count):
    rows = []
    for item in proposals or []:
        if isinstance(item, dict):
            vocalised = item.get(
                "vocalised", item.get("text", ""))
            confidence = item.get("confidence")
            source = item.get("source")
        else:
            vocalised, confidence = item[0], item[1]
            source = item[2] if len(item) > 2 else None
        vocalised = str(vocalised or "")
        if not vocalised.strip():
            raise ValueError(
                "each proposal needs a vocalised word")
        confidence = float(confidence)
        if not 0.0 <= confidence <= 1.0:
            raise ValueError(
                "proposal confidence must be in [0, 1]")
        rows.append({"vocalised": vocalised,
                     "confidence": confidence,
                     "source": source})
    if len(rows) != count:
        raise ValueError(
            "proposals must align 1:1 with the words "
            "(%d proposals, %d words)" % (len(rows), count))
    return rows


def tashkeel_gate_apply(text, proposals,
                        threshold=DIACTAG_THRESHOLD_DEFAULT):
    """طبّق مقترحات التشكيل على ``text`` حيث تبلغ الثقة
    ``threshold`` فقط.

    ``proposals`` محاذية 1:1 لكلمات النص المفصولة
    ببياض؛ كل مقترح ``{"vocalised", "confidence"}`` أو
    زوج. قرار كل كلمة واحد من: ``hand`` (مشكولة أصلًا،
    تبقى بايتًا ببايت والمقترح مُهمَل مدقَّق)،
    ``rejected-mismatch`` (المقترح يعيد كتابة الحروف)،
    ``rejected-invalid`` (كومة علامات غير قياسية)،
    ``abstained`` (الثقة تحت العتبة، تبقى عارية
    للمراجعة) أو ``applied``. الفواصل محفوظة تمامًا؛
    والهاش يثبّت النص+العتبة+كل قرار."""
    text = str(text or "")
    threshold = float(threshold)
    if not 0.0 < threshold <= 1.0:
        raise ValueError("threshold must be in (0, 1]")
    parts = re.split(r"(\s+)", text)
    words = [p for p in parts if p and not p.isspace()]
    if not words:
        raise ValueError("text must contain words")
    props = _proposals(proposals, len(words))
    decisions = []
    for index, (word, prop) in enumerate(zip(words, props)):
        vocalised, confidence = (prop["vocalised"],
                                 prop["confidence"])
        hand = any(ch in _MARKS for ch in word)
        if hand:
            decision, output = "hand", word
        elif _bare(vocalised) != _bare(word):
            decision, output = "rejected-mismatch", word
        elif not _stack_ok(vocalised):
            decision, output = "rejected-invalid", word
        elif confidence < threshold:
            decision, output = "abstained", word
        else:
            decision, output = "applied", vocalised
        decisions.append({
            "index": index, "word": word,
            "proposal": vocalised,
            "confidence": round(confidence, 6),
            "decision": decision, "output": output,
            "ignored": bool(hand and vocalised != word),
            "marks_added":
                sum(ch in _MARKS for ch in output)
                - sum(ch in _MARKS for ch in word),
        })
    rebuilt, cursor = [], 0
    for part in parts:
        if part and not part.isspace():
            rebuilt.append(decisions[cursor]["output"])
            cursor += 1
        else:
            rebuilt.append(part)
    tally = {}
    for d in decisions:
        tally[d["decision"]] = tally.get(d["decision"], 0) + 1
    applied = [d for d in decisions
               if d["decision"] == "applied"]
    measured = {
        "status": "completed",
        "threshold": threshold,
        "input_text": text,
        "output_text": "".join(rebuilt),
        "word_count": len(words),
        "decisions": decisions,
        "applied_count": tally.get("applied", 0),
        "hand_count": tally.get("hand", 0),
        "abstained_count": tally.get("abstained", 0),
        "rejected_count": (tally.get("rejected-mismatch", 0)
                           + tally.get("rejected-invalid", 0)),
        "review_words": [d["word"] for d in decisions
                         if d["decision"] == "abstained"],
        "abstain_share": round(
            tally.get("abstained", 0) / len(words), 6),
        "mean_applied_confidence": round(
            sum(d["confidence"] for d in applied)
            / len(applied), 6) if applied else None,
        "min_applied_confidence": min(
            (d["confidence"] for d in applied), default=None),
    }
    canon = {"text": text, "threshold": threshold,
             "decisions": [[d["word"], d["output"],
                            d["decision"], d["confidence"]]
                           for d in decisions]}
    measured["sha256"] = hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()
    return measured


def _declared(bundle):
    """استخرج (label, text, proposals, threshold)."""
    if not isinstance(bundle, dict):
        return None, None, None, None
    source = bundle.get("source")
    if isinstance(source, dict):
        label = source.get("label") or source.get("name")
        text = bundle.get("text", source.get("text"))
        proposals = bundle.get("proposals",
                               source.get("proposals"))
        threshold = bundle.get("threshold",
                               source.get("threshold"))
    else:
        label = source
        text = bundle.get("text")
        proposals = bundle.get("proposals")
        threshold = bundle.get("threshold")
    if threshold is None:
        threshold = DIACTAG_THRESHOLD_DEFAULT
    return label, text, proposals, threshold


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    label, text, proposals, threshold = _declared(bundle)
    complete = True
    derived = None
    if text and proposals:
        try:
            derived = tashkeel_gate_apply(
                text, proposals, threshold)
        except (ValueError, TypeError):
            derived = None
    facts = {
        "word_count": derived["word_count"] if derived else 0,
        "applied_count":
            derived["applied_count"] if derived else 0,
        "hand_count": derived["hand_count"] if derived else 0,
        "abstained_count":
            derived["abstained_count"] if derived else 0,
        "rejected_count":
            derived["rejected_count"] if derived else 0,
        "abstain_share":
            derived["abstain_share"] if derived else None,
        "mean_applied_confidence":
            derived["mean_applied_confidence"]
            if derived else None,
        "threshold": threshold,
        "sha256": measured.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("diactag-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(label or "").strip():
        add("diactag-source-undeclared", "error",
            "diacritiser source not declared",
            "declare source (model + version)", "declared")
        complete = False
    if not str(text or "").strip():
        add("diactag-text-undeclared", "error",
            "no text declared",
            "declare the verbatim text", "declared")
        complete = False
    if not proposals:
        add("diactag-proposals-undeclared", "error",
            "no proposals declared",
            "declare per-word vocalised + confidence",
            "declared")
        complete = False
    elif derived is None and text:
        add("diactag-invalid-input", "error",
            "proposals do not align with the text or a "
            "confidence is out of range",
            "one proposal per word, confidence in [0,1]",
            "gated")
        complete = False
    try:
        threshold_f = float(threshold)
    except (TypeError, ValueError):
        threshold_f = -1.0
    if threshold_f < DIACTAG_THRESHOLD_MIN:
        add("diactag-threshold-low", "error",
            "threshold %.2f under the %.2f floor"
            % (threshold_f, DIACTAG_THRESHOLD_MIN),
            "never ship guesses; raise the threshold",
            "gated")
    elif threshold_f < DIACTAG_THRESHOLD_DEFAULT:
        add("diactag-threshold-loose", "warning",
            "threshold %.2f under the %.2f default"
            % (threshold_f, DIACTAG_THRESHOLD_DEFAULT),
            "looser than default; check the applied set",
            "gated")
    if derived is not None:
        if measured.get("output_text") != \
                derived["output_text"] or \
                measured.get("decisions") != \
                derived["decisions"]:
            add("diactag-measured-mismatch", "error",
                "shipped output is not the gated result "
                "of the declared proposals",
                "ship tashkeel_gate_apply(...) verbatim",
                "output")
        for dec in measured.get("decisions") or []:
            if not isinstance(dec, dict):
                continue
            if dec.get("decision") == "applied" and \
                    float(dec.get("confidence", 0)) \
                    < threshold_f:
                add("diactag-applied-below-threshold",
                    "error",
                    "word %r applied at confidence %s "
                    "under threshold %.2f"
                    % (dec.get("word"),
                       dec.get("confidence"), threshold_f),
                    "abstain under threshold, never apply",
                    "gated")
            if dec.get("decision") == "hand" and \
                    dec.get("output") != dec.get("word"):
                add("diactag-hand-overwritten", "error",
                    "hand-vocalised word %r was overwritten"
                    % (dec.get("word"),),
                    "hand tashkeel is never overwritten",
                    "hand")
        for dec in derived["decisions"]:
            if dec["decision"] == "rejected-mismatch":
                add("diactag-letter-rewrite", "error",
                    "proposal %r rewrites the letters of "
                    "%r" % (dec["proposal"], dec["word"]),
                    "marks only; letters stay verbatim",
                    "letters")
            elif dec["decision"] == "rejected-invalid":
                add("diactag-invalid-marks", "error",
                    "proposal %r has a non-canonical mark "
                    "stack" % (dec["proposal"],),
                    "shadda first, then one vowel per "
                    "letter", "letters")
        if derived["abstain_share"] > DIACTAG_ABSTAIN_MAX:
            add("diactag-mostly-abstained", "error",
                "%.0f%% of words abstained; the model is "
                "not covering this text"
                % (100 * derived["abstain_share"],),
                "vocalise by hand or use a better model",
                "abstain")
        elif derived["abstain_share"] > DIACTAG_ABSTAIN_WARN:
            add("diactag-many-abstained", "warning",
                "%.0f%% of words abstained to review"
                % (100 * derived["abstain_share"],),
                "review the abstained words by hand",
                "abstain")
        if measured.get("sha256") != derived["sha256"]:
            add("diactag-sha-mismatch", "error",
                "sha256 does not pin text+threshold+"
                "decisions",
                "pin the exact shipped bundle", "output")
            complete = False
    statuses = []
    for status in (bundle.get("status")
                   if isinstance(bundle, dict) else None,
                   measured.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in DIACTAG_STATUSES:
            add("diactag-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("diactag-output-failed", "error",
                "the diacritisation failed",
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
                "code": "diactag-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "diactag-accept-unknown-code",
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
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("diactag bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    label, text, proposals, threshold = _declared(bundle)
    measured = dict(bundle.get("measured") or {})
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": label,
            "text": text,
            "proposals": proposals,
            "threshold": threshold,
            "status": bundle.get("status",
                                 measured.get("status")),
            "measured": measured,
            "accepted": accepted}


def diactag_plan(bundle):
    """خطّط بوابة diactag. ``bundle`` هو ``{"film":
    {"name"}, "source": <label>, "text": ...,
    "proposals": [...], "threshold": 0.85, "measured":
    <مخرج tashkeel_gate_apply>, "status", "accepted":
    [...]}``. الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا
    (تبويب وكلمات يد وحروف وامتناع وهاش معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "diactag", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "diactag_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "diactag_verified": verified,
        "facts": facts})
    return normalised


def diactag_check(plan):
    """تحقق من قاموس :func:`diactag_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "diactag":
        raise ValueError("not a diactag_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "diactag_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "diactag_verified": verified,
            "facts": facts,
            "coverage": diactag_coverage()}


def diactag_report(plan):
    """نتيجة البوابة + عدّ لكل كود لتشكيل واحد."""
    result = diactag_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = diactag_text(plan)
    return result


def diactag_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = diactag_check(plan)
    lines = ["diactag: %d error(s), %d warning(s), "
             "diactag_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["diactag_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def diactag_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    tashkeel_gate_apply تبوّب مقترحات مشكّل بالثقة؛
    إنتاج المقترحات (النموذج نفسه) يبقى خارج الوردة ولا
    يُخترع هنا."""
    pipeline = [
        ("declared", "covered",
         "film, source, text, proposals"),
        ("gated", "covered", "threshold applied per word"),
        ("hand", "covered", "hand words byte-identical"),
        ("letters", "covered",
         "verbatim letters, canonical marks"),
        ("abstain", "covered", "review list, share capped"),
        ("output", "covered", "output re-derived, sha"),
    ]
    return {"total": len(DIACTAG_GUARANTEES),
            "enforced": len(DIACTAG_GUARANTEES),
            "guarantees": [g[0] for g in DIACTAG_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {text, proposals, threshold?, film,
    source} فيُطبَّق التبويب هنا (mode: "apply")؛ بلا
    قياس وبلا مقترحات تُحكم الحزمة كما هي (mode:
    "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("diactag needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        label, text, proposals, threshold = _declared(bundle)
        if not text or not proposals:
            raise ValueError(
                "diactag needs measured, or text+proposals")
        bundle["measured"] = tashkeel_gate_apply(
            text, proposals, threshold)
        bundle.setdefault("status",
                          bundle["measured"]["status"])
        mode = "apply"
    report = diactag_report(diactag_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "apply":
        report["measured"] = bundle["measured"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التشكيل المبوَّب بالثقة: طبّق مقترحات "
        "مشكّل آلي فقط حيث تبلغ الثقة عتبة معلنة (افتراضي "
        "0.85 وأرضية 0.70)، كلمات اليد المشكولة لا تُمسّ "
        "والمقترح عليها مُهمَل مدقَّق، مقترح يعيد كتابة "
        "الحروف أو بكومة علامات غير قياسية مرفوض، وتحت "
        "العتبة امتناع لقائمة مراجعة بشرية بحصة مسقوفة، "
        "بهاش مثبّت — بخلاف phoneme_timing التي تنتج "
        "الصورة المنطوقة من نص مشكول، هذه تقرر أي تشكيل "
        "آلي يصل الشاشة أصلًا",
        "film{name}, source, text, proposals[], "
        "threshold?, measured? | text + proposals[] + "
        "threshold?, accepted?"),
}
