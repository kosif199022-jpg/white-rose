"""بوابة تقطيع إشارات الترجمة (film.cueseg).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``cue segmentation`` في القلم الحي (هبطت على main بعد
``978196f`` حتى ``90d1663``): كلمات محاذاة بتوقيتاتها
يجب أن تُقطع إشاراتٍ ينهيها القارئ — كسر عند الجملة
والعبارة مفضّل، سطور ملفوفة متوازنة تحت سقف حروف،
مدة عرض تكفي سرعة القراءة (حرف/ث) ولا تتجاوز الإشارة
التالية أبدًا، وفجوات النَّفَس كسور قسرية. هنا حلّ
دقيق بالبرمجة الديناميكية فوق كل مدى ممكن: التكلفة
عدد الإشارات وسرعة القراءة واختلال السطور والكلمات
اليتيمة والكسر وسط العبارة، وكسر الجملة مكافأ،
فالمشحون هو أرخص قطع مقروء لا أول قطع جشع. الكلمات
حرفية وتبلّط المدخل، وكلمة أوسع من السطر أو أسرع من
السقف تُعلَّم ولا تُقسم أو يعاد توقيتها صامتًا. الفكرة
والعتبات مدروسة من مرجع القلم (نموذج subcap عنده
نموذج فقط بلا كود منسوخ وأوزان محاذاته مستبعدة —
التوقيتات من المصدر المعلن)؛ الكود هنا من الصفر
بمكتبة قياسية فقط، بلا استيراد من القلم وبلا نسخ حرفي.

الفرق عن القدرات القريبة: ``film.caption_qa`` تحكم على
ملف ترجمة قائم ضد نصه، و``film.word_caption`` تبني
إشارات كلمة-كلمة، و``film.cue_mark_audit`` تدقق علامات
ضد الإيقاع. هذه تقرر أين تُقطع الكلمات المحاذاة أصلًا
وتحكم على القطع المشحون.

- :func:`cue_segment` القطع نفسه: إشارات بسطور ملفوفة
  وتوقيت عرض وسرعة قراءة وسبب كسر وتكلفة، ومجاميع
  وهاش ``sha256`` يثبّت الكلمات+المعاملات+الإشارات.
- البوابة ``cueseg_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, words, params,
  measured, status, accepted} بست ضمانات: إعلان، قطع
  أرخص معاد اشتقاقه، سطور وحروف وسرعة مسقوفة، مدة
  وفجوة محترمتان، كلمات تبلّط المدخل حرفيًا، ومخرج
  بهاش مثبّت. الإعفاءات ``accepted`` بكود دقيق + سبب
  مكتوب؛ التحذير وحده يسحب ``cueseg_verified``
  وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: المحاذاة نفسها (أي كلمة تُقال متى) تبقى عند
مصدر التوقيت ولا تُخترع هنا؛ وكلمة واحدة فوق السقف
تبقى إشارة معلَّمة توقف الشحن حتى تُوسَّع المعاملات
بوعي أو تُصلح الكلمة.
"""

import hashlib
import json

CAPABILITY = "film.cueseg"

CUESEG_GUARANTEES = (
    ("declared", "الفيلم والمصدر والكلمات والمعاملات معلنة"),
    ("segmented", "أرخص قطع مقروء معاد اشتقاقه"),
    ("readable", "السطور والحروف وسرعة القراءة مسقوفة"),
    ("timing", "المدة والفجوة بين الإشارات محترمتان"),
    ("verbatim", "الكلمات تبلّط المدخل حرفيًا"),
    ("output", "الإشارات معاد اشتقاقها والهاش مثبّت"),
)
CUESEG_STATUSES = ("completed", "failed")
CUESEG_CPS_WARN = 17.0
CUESEG_DEFAULTS = {
    "max_chars": 32, "max_lines": 2,
    "min_duration_s": 1.0, "max_duration_s": 7.0,
    "max_cps": 20.0, "min_gap_s": 0.08,
    "force_gap_s": 0.8,
}
_SENTENCE_END = (".", "!", "?", "؟", "…")
_CLAUSE_END = (",", ";", ":", "،", "؛")


def _params(params):
    merged = dict(CUESEG_DEFAULTS)
    if params:
        if not isinstance(params, dict):
            raise ValueError("params must be a dict")
        unknown = sorted(set(params) - set(CUESEG_DEFAULTS))
        if unknown:
            raise ValueError(
                "unknown cue params %s" % unknown)
        merged.update(params)
    merged["max_chars"] = int(merged["max_chars"])
    merged["max_lines"] = int(merged["max_lines"])
    for key in ("min_duration_s", "max_duration_s",
                "max_cps", "min_gap_s", "force_gap_s"):
        merged[key] = float(merged[key])
    if merged["max_chars"] < 8 \
            or not 1 <= merged["max_lines"] <= 3 \
            or merged["min_duration_s"] <= 0 \
            or merged["max_duration_s"] \
            < merged["min_duration_s"] \
            or merged["max_cps"] <= 0 \
            or merged["min_gap_s"] < 0 \
            or merged["force_gap_s"] < 0:
        raise ValueError("cue params out of range")
    return merged


def _words(words):
    out = []
    for item in words or []:
        if isinstance(item, dict):
            word = item.get("word", item.get("text", ""))
            start = item.get("start_s", item.get("start"))
            end = item.get("end_s", item.get("end"))
        else:
            word, start, end = item
        word = str(word).strip()
        start, end = float(start), float(end)
        if not word or start < 0 or end < start:
            raise ValueError(
                "each word needs text and 0<=start<=end")
        if out and start < out[-1]["start_s"]:
            raise ValueError(
                "word timings must be in start order")
        out.append({"word": word, "start_s": start,
                    "end_s": end})
    if not out:
        raise ValueError("words must be non-empty")
    return out


def _wrap(texts, max_chars, max_lines):
    """لفّ متوازن لنصوص الكلمات، أو None إن لم يتسع.
    كلمة واحدة فوق العرض تلفّ نفسها (تُعلَّم عند
    المستدعي ولا تُقسم أبدًا)."""
    if len(texts) == 1 and len(texts[0]) > max_chars:
        return [texts[0]]
    joined = " ".join(texts)
    if len(joined) <= max_chars:
        return [joined]
    if max_lines < 2:
        return None
    best = None
    for cut in range(1, len(texts)):
        left = " ".join(texts[:cut])
        right = " ".join(texts[cut:])
        if len(left) > max_chars or len(right) > max_chars:
            continue
        score = (max(len(left), len(right)),
                 abs(len(left) - len(right)))
        if best is None or score < best[0]:
            best = (score, [left, right])
    if best is not None:
        return best[1]
    if max_lines >= 3:
        lines, current = [], ""
        for text in texts:
            cand = (current + " " + text).strip()
            if len(cand) <= max_chars:
                current = cand
            else:
                lines.append(current)
                current = text
        lines.append(current)
        if len(lines) <= 3 and all(
                len(line) <= max_chars for line in lines):
            return lines
    return None


def _candidate(words, i, j, p):
    """إشارة ممكنة words[i:j] بتكلفتها، أو None."""
    span = words[i:j]
    texts = [w["word"] for w in span]
    lines = _wrap(texts, p["max_chars"], p["max_lines"])
    if lines is None:
        return None
    if any(b["start_s"] - a["end_s"] > p["force_gap_s"]
           for a, b in zip(span, span[1:])):
        return None
    start = span[0]["start_s"]
    speech_end = span[-1]["end_s"]
    if speech_end - start > p["max_duration_s"]:
        return None
    text = " ".join(texts)
    chars = len(text)
    desired = max(speech_end - start, p["min_duration_s"],
                  chars / p["max_cps"])
    cap = p["max_duration_s"]
    if j < len(words):
        cap = min(cap, words[j]["start_s"]
                  - p["min_gap_s"] - start)
    duration = min(desired, cap)
    duration = max(duration, speech_end - start)
    duration = min(duration, p["max_duration_s"])
    if duration <= 0:
        return None
    cps = chars / duration
    single = len(span) == 1
    if cps > p["max_cps"] and not single:
        return None
    overflow = any(len(line) > p["max_chars"]
                   for line in lines)
    last = texts[-1]
    sentence = last.endswith(_SENTENCE_END)
    clause = last.endswith(_CLAUSE_END)
    cost = 1.0 + 2.0 * (cps / p["max_cps"]) ** 2
    if len(lines) == 2:
        cost += abs(len(lines[0]) - len(lines[1])) \
            / p["max_chars"]
    if single and not sentence:
        cost += 3.0
    elif len(span) == 2:
        cost += 0.5
    if duration < p["min_duration_s"]:
        cost += 2.0 * (p["min_duration_s"] - duration)
    if overflow:
        cost += 10.0
    if j < len(words):
        if words[j]["start_s"] - speech_end \
                > p["force_gap_s"]:
            cost -= 1.0
            reason = "gap"
        elif sentence:
            cost -= 1.5
            reason = "sentence"
        elif clause:
            cost -= 0.7
            reason = "clause"
        else:
            cost += 0.8
            reason = "optimal"
    else:
        reason = "end"
    return {
        "start_s": round(start, 6),
        "end_s": round(start + duration, 6),
        "speech_start_s": round(start, 6),
        "speech_end_s": round(speech_end, 6),
        "duration_s": round(duration, 6),
        "text": text, "lines": lines,
        "words": [dict(w) for w in span],
        "chars": chars, "cps": round(cps, 6),
        "break_after": reason,
        "overflow": overflow,
        "cost": round(cost, 6),
    }


def cue_segment(words, params=None):
    """اقطع كلمات محاذاة إلى إشارات ترجمة مقروءة.

    ``words`` عناصر ``(word, start_s, end_s)`` أو
    قواميس؛ ``params`` تتجاوز ``CUESEG_DEFAULTS``
    (افتراضي عمودي: 32 حرفًا، سطران، 1–7ث، 20 حرف/ث،
    فجوة 0.08ث، وفجوات نَفَس فوق 0.8ث تفرض كسرًا).
    القطع هو أرخص تقسيم ممكن بدقة (برمجة ديناميكية):
    كسر الجملة والعبارة مكافأ، والكسر وسط العبارة
    واليتيمة واختلال السطور والقراءة السريعة معاقبة.
    يعيد الإشارات بسطورها وتوقيت عرضها وسرعتها وسبب
    كسرها، ومجاميع وهاشًا مثبّتًا؛ الكلمات حرفية ولا
    شيء يعاد توقيته داخل إشارة."""
    p = _params(params)
    ws = _words(words)
    n = len(ws)
    # dp[j] = (تكلفة، i) أرخص قطع لـ words[:j].
    dp = {0: (0.0, None)}
    cand = {}
    for j in range(1, n + 1):
        best = None
        for i in range(j - 1, -1, -1):
            if i not in dp:
                continue
            cue = _candidate(ws, i, j, p)
            if cue is None:
                if sum(len(w["word"]) + 1
                       for w in ws[i:j]) \
                        > p["max_chars"] * p["max_lines"] + 1 \
                        and j - i > 1:
                    break
                continue
            cand[(i, j)] = cue
            total = dp[i][0] + cue["cost"]
            if best is None or total < best[0]:
                best = (total, i)
        if best is not None:
            dp[j] = best
    if n not in dp:
        raise ValueError(
            "no readable cue cut exists under these "
            "params; loosen max_chars/max_cps/max_duration")
    cuts, j = [], n
    while j > 0:
        i = dp[j][1]
        cuts.append((i, j))
        j = i
    cues = []
    for index, (i, j) in enumerate(reversed(cuts)):
        cue = dict(cand[(i, j)])
        cue["index"] = index
        cues.append(cue)
    measured = {
        "status": "completed",
        "params": p,
        "cues": cues,
        "cue_count": len(cues),
        "word_count": n,
        "total_cost": round(dp[n][0], 6),
        "max_cps": max(c["cps"] for c in cues),
        "max_lines_used": max(len(c["lines"])
                              for c in cues),
        "sentence_breaks": sum(
            1 for c in cues
            if c["break_after"] == "sentence"),
        "overflow_cues": sum(1 for c in cues
                             if c["overflow"]),
    }
    canon = {"params": p, "words": ws,
             "cues": [{k: c[k] for k in (
                 "start_s", "end_s", "text", "lines")}
                 for c in cues]}
    measured["sha256"] = hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()
    return measured


def _declared(bundle):
    """استخرج (label, words, params) من الحزمة."""
    if not isinstance(bundle, dict):
        return None, None, None
    source = bundle.get("source")
    if isinstance(source, dict):
        label = source.get("label") or source.get("name")
        words = bundle.get("words", source.get("words"))
        params = bundle.get("params", source.get("params"))
    else:
        label = source
        words = bundle.get("words")
        params = bundle.get("params")
    return label, words, params


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    label, words, params = _declared(bundle)
    complete = True
    derived = None
    if words:
        try:
            derived = cue_segment(words, params)
        except (ValueError, TypeError):
            derived = None
    facts = {
        "cue_count": derived["cue_count"] if derived else 0,
        "word_count": derived["word_count"]
        if derived else 0,
        "max_cps": derived["max_cps"] if derived else None,
        "max_lines_used": derived["max_lines_used"]
        if derived else 0,
        "sentence_breaks": derived["sentence_breaks"]
        if derived else 0,
        "total_cost": derived["total_cost"]
        if derived else None,
        "sha256": measured.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("cueseg-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(label or "").strip():
        add("cueseg-source-undeclared", "error",
            "timing source not declared",
            "declare source (aligned words)", "declared")
        complete = False
    if not words:
        add("cueseg-words-undeclared", "error",
            "no aligned words declared",
            "declare words verbatim with timings",
            "declared")
        complete = False
    elif derived is None:
        add("cueseg-no-readable-cut", "error",
            "no readable cue cut under declared params",
            "loosen max_chars/max_cps or fix timings",
            "segmented")
        complete = False
    if derived is not None:
        p = derived["params"]
        if measured.get("cues") != derived["cues"] \
                or measured.get("cue_count") \
                != derived["cue_count"] \
                or measured.get("params") != p:
            add("cueseg-measured-mismatch", "error",
                "shipped cues are not the cheapest "
                "readable cut of the declared words",
                "ship cue_segment(...) verbatim",
                "segmented")
        flat = [w["word"] for c in derived["cues"]
                for w in c["words"]]
        declared = [w["word"] for w in _words(words)]
        if flat != declared:
            add("cueseg-verbatim-broken", "error",
                "cue words do not tile the declared words",
                "never drop, reorder or rewrite a word",
                "verbatim")
        for cue in derived["cues"]:
            if cue["overflow"]:
                add("cueseg-line-overflow", "error",
                    "cue %d has a word wider than %d chars"
                    % (cue["index"], p["max_chars"]),
                    "widen the line or shorten the word; "
                    "never split it silently", "readable")
            if len(cue["lines"]) > p["max_lines"]:
                add("cueseg-too-many-lines", "error",
                    "cue %d wraps to %d lines"
                    % (cue["index"], len(cue["lines"])),
                    "cut earlier", "readable")
            if cue["cps"] > p["max_cps"]:
                add("cueseg-reading-too-fast", "error",
                    "cue %d reads at %.1f chars/s over %.1f"
                    % (cue["index"], cue["cps"],
                       p["max_cps"]),
                    "cut earlier or hold the cue longer",
                    "readable")
            elif cue["cps"] > CUESEG_CPS_WARN:
                add("cueseg-reading-fast", "warning",
                    "cue %d reads at %.1f chars/s"
                    % (cue["index"], cue["cps"]),
                    "near the reading-speed cap",
                    "readable")
            if cue["duration_s"] > p["max_duration_s"] \
                    or cue["duration_s"] < 0.4:
                add("cueseg-duration-out", "error",
                    "cue %d shows %.2fs"
                    % (cue["index"], cue["duration_s"]),
                    "keep cues inside the duration band",
                    "timing")
            elif cue["duration_s"] < p["min_duration_s"]:
                add("cueseg-duration-short", "warning",
                    "cue %d shows %.2fs under the %.1fs "
                    "floor" % (cue["index"],
                               cue["duration_s"],
                               p["min_duration_s"]),
                    "dense speech; check it can be read",
                    "timing")
        for a, b in zip(derived["cues"],
                        derived["cues"][1:]):
            if b["start_s"] - a["end_s"] \
                    < p["min_gap_s"] - 1e-9:
                add("cueseg-gap-too-small", "error",
                    "cues %d-%d leave %.3fs gap"
                    % (a["index"], b["index"],
                       b["start_s"] - a["end_s"]),
                    "leave the declared inter-cue gap",
                    "timing")
        orphans = [c for c in derived["cues"]
                   if len(c["words"]) == 1
                   and c["break_after"] not in
                   ("sentence", "end")]
        if orphans:
            add("cueseg-orphan-cues", "warning",
                "%d single-word cue(s) mid-phrase"
                % len(orphans),
                "orphans flash; merge if timing allows",
                "readable")
        if measured.get("sha256") != derived["sha256"]:
            add("cueseg-sha-mismatch", "error",
                "sha256 does not pin words+params+cues",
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
        if status not in CUESEG_STATUSES:
            add("cueseg-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("cueseg-output-failed", "error",
                "the cue segmentation failed",
                "fix the segmentation before shipping",
                "output")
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
                "code": "cueseg-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "cueseg-accept-unknown-code",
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
        raise ValueError("cueseg bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    label, words, params = _declared(bundle)
    measured = dict(bundle.get("measured") or {})
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": label,
            "words": words,
            "params": params,
            "status": bundle.get("status",
                                 measured.get("status")),
            "measured": measured,
            "accepted": accepted}


def cueseg_plan(bundle):
    """خطّط بوابة cueseg. ``bundle`` هو ``{"film":
    {"name"}, "source": <label>, "words": [...],
    "params": {...}, "measured": <مخرج cue_segment>,
    "status", "accepted": [...]}``. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا (قطع وقراءة وتوقيت وتبليط
    حرفي وهاش معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "cueseg", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "cueseg_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "cueseg_verified": verified,
        "facts": facts})
    return normalised


def cueseg_check(plan):
    """تحقق من قاموس :func:`cueseg_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "cueseg":
        raise ValueError("not a cueseg_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "cueseg_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "cueseg_verified": verified,
            "facts": facts,
            "coverage": cueseg_coverage()}


def cueseg_report(plan):
    """نتيجة البوابة + عدّ لكل كود لقطع واحد."""
    result = cueseg_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = cueseg_text(plan)
    return result


def cueseg_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = cueseg_check(plan)
    lines = ["cueseg: %d error(s), %d warning(s), "
             "cueseg_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["cueseg_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def cueseg_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    cue_segment تقطع الكلمات المحاذاة لأرخص إشارات
    مقروءة بمعاملات معلنة؛ المحاذاة نفسها تبقى عند
    مصدر التوقيت ولا تُخترع هنا."""
    pipeline = [
        ("declared", "covered",
         "film, source, words, params"),
        ("segmented", "covered", "exact DP cheapest cut"),
        ("readable", "covered", "lines/chars/cps capped"),
        ("timing", "covered", "duration + gap honoured"),
        ("verbatim", "covered", "words tile the input"),
        ("output", "covered", "cues re-derived, sha"),
    ]
    return {"total": len(CUESEG_GUARANTEES),
            "enforced": len(CUESEG_GUARANTEES),
            "guarantees": [g[0] for g in CUESEG_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words, params?, film, source}
    فيُقطع هنا (mode: "segment")؛ بلا قياس وبلا كلمات
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("cueseg needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        label, words, params = _declared(bundle)
        if not words:
            raise ValueError(
                "cueseg needs measured, or words")
        bundle["measured"] = cue_segment(words, params)
        bundle.setdefault("status",
                          bundle["measured"]["status"])
        mode = "segment"
    report = cueseg_report(cueseg_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "segment":
        report["measured"] = bundle["measured"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تقطيع إشارات الترجمة: اقطع الكلمات المحاذاة "
        "لأرخص إشارات مقروءة ببرمجة ديناميكية دقيقة — كسر "
        "الجملة والعبارة مكافأ، سطور متوازنة تحت سقف حروف، "
        "مدة تكفي سرعة القراءة ولا تتجاوز التالية، فجوات "
        "النَّفَس كسور قسرية، والكلمة فوق السطر تُعلَّم ولا "
        "تُقسم صامتًا، بهاش مثبّت — بخلاف caption_qa التي "
        "تحكم على ملف قائم، هذه تقرر أين يُقطع أصلًا",
        "film{name}, source, words[], params?, measured? | "
        "words[] + params?, accepted?"),
}
