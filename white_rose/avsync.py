"""بوابة تزامن الصوت والصورة (film.avsync).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``film_avsync`` في القلم الحي (هبطت على main بعد
``90189f7`` حتى ``50a4f67``): مراجع لا يسمع ولا يشاهد
يحتاج إثباتًا أن الصوت يقع على الصورة — لحظات الضربة
(بدايات الكلمات، الإيقاعات، الاصطدامات) يجب أن تتطابق
مع تغيرات الصورة (القطعات، إبراز الكلمات، ضربات
الإيماء). هنا تُزوَّج كل تغيّرة صورة بأقرب بداية صوت
غير مستعملة داخل نافذة معلنة (جشع عالمي بأصغر
|إزاحة| حتى لا تسرق زوجة قريبة شريكًا وحيدًا لأخرى
أبعد)، وتُقاس الإزاحة بالملي ثانية (صوت − صورة؛
الموجب = الصوت متأخر) ووسيطها ومتوسطها وانتشارها،
وانجرافها الخطي ملي ثانية/ثانية عبر المقطع، والأحداث
غير المزوَّجة على الجانبين، وإزاحة الصوت الثابتة التي
تُوسّط الوسيط على الصفر والباقي بعدها. الفكرة والعتبات
مدروسة من مرجع القلم (فكرة review-av-timeline عنده
نموذج فقط بلا كود منسوخ واعتمادها على canvas مستبعد —
الأحداث مدخل معلن)؛ الكود هنا من الصفر بمكتبة قياسية
فقط، بلا استيراد من القلم وبلا نسخ حرفي.

الفرق عن القدرات القريبة: ``film.cue_mark_audit``
تدقق علامات الكلمات مقابل الإيقاع، و``film.beat_map``
و``film.wave_align`` خرائط إيقاع ومحاذاة موجة. هذه
تقيس إزاحة الصورة-إلى-الصوت وانجرافها من أحداث معلنة
وتحكم على المشحون.

- :func:`av_sync_measure` القياس نفسه: تزويج واحد-لواحد
  وإحصاءات وإزاحة تصحيح وباقٍ وهاش ``sha256`` يثبّت
  المدخلات+الأزواج.
- البوابة ``avsync_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, audio_onsets,
  picture_changes, duration_s, max_pair_ms, measured,
  status, accepted} بست ضمانات: إعلان، أزواج كافية،
  إزاحة وسيطة وباقٍ مسقوفان، انجراف مسقوف، غير
  المزوَّج مسقوف، ومخرج معاد اشتقاقه بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``avsync_verified`` وبالتالي الجاهزية،
  حتى لو أُعفي.

حد صريح: كشف البدايات وتغيرات الصورة من الوسائط يبقى
خارج الوردة ولا يُخترع هنا؛ الأحداث مدخل معلن.
"""

import hashlib
import json
import statistics

CAPABILITY = "film.avsync"

AVSYNC_GUARANTEES = (
    ("declared", "الفيلم والمصدر والمدة والأحداث معلنة"),
    ("pairs", "لحظات ضربة مزوَّجة فريدة كافية"),
    ("offset", "إزاحة الصورة-إلى-الصوت الوسيطة مسقوفة"),
    ("drift", "انجراف الإزاحة عبر المقطع مسقوف"),
    ("unmatched", "الأحداث غير المزوَّجة مسقوفة"),
    ("output", "المخرج معاد اشتقاقه والهاش مثبّت"),
)
AVSYNC_STATUSES = ("completed", "failed")
AVSYNC_PAIR_WINDOW_MS = 250.0
AVSYNC_MIN_PAIRS = 3
AVSYNC_OFFSET_WARN_MS = 40.0
AVSYNC_OFFSET_MAX_MS = 80.0
AVSYNC_RESIDUAL_WARN_MS = 80.0
AVSYNC_RESIDUAL_MAX_MS = 120.0
AVSYNC_DRIFT_WARN_MS_S = 2.0
AVSYNC_DRIFT_MAX_MS_S = 5.0
AVSYNC_UNMATCHED_WARN = 0.20
AVSYNC_UNMATCHED_MAX = 0.40


def _events(events, name):
    rows = []
    for item in events or []:
        if isinstance(item, dict):
            t = item.get("t", item.get(
                "time", item.get("at")))
            label = item.get("label")
        elif isinstance(item, (list, tuple)):
            t = item[0]
            label = item[1] if len(item) > 1 else None
        else:
            t, label = item, None
        t = float(t)
        if t < 0:
            raise ValueError(
                "%s times must be >= 0" % name)
        rows.append({"t": round(t, 6), "label": label})
    rows.sort(key=lambda e: e["t"])
    return rows


def av_sync_measure(audio_onsets, picture_changes,
                    duration_s=None,
                    max_pair_ms=AVSYNC_PAIR_WINDOW_MS):
    """زوّج بدايات الصوت بتغيرات الصورة وقِس التزامن.

    الأحداث أزمنة بالثواني (أعداد، أو أزواج
    ``(t, label)``، أو قواميس ``{"t", "label"}``).
    التزويج واحد-لواحد، جشع عالمي بأصغر |إزاحة| داخل
    ``max_pair_ms``. الإزاحة صوت − صورة بالملي ثانية
    (الموجب = الصوت متأخر). يرجع الأزواج وغير
    المزوَّج على الجانبين والوسيط/المتوسط/الانتشار
    وميل الانجراف ملي ثانية/ثانية (أقل مربعات على
    أزمنة الأزواج) و``correction_shift_s`` الثابتة
    لتوسيط الوسيط على الصفر والباقي بعدها وهاشًا يثبّت
    المدخلات+الأزواج."""
    onsets = _events(audio_onsets, "audio onset")
    changes = _events(picture_changes, "picture change")
    if not onsets:
        raise ValueError("audio_onsets must not be empty")
    if not changes:
        raise ValueError(
            "picture_changes must not be empty")
    max_pair_ms = float(max_pair_ms)
    if not 0 < max_pair_ms <= 1000:
        raise ValueError("max_pair_ms must be in (0, 1000]")
    if duration_s is not None:
        duration_s = float(duration_s)
        if duration_s <= 0:
            raise ValueError("duration_s must be > 0")
        for e in onsets + changes:
            if e["t"] > duration_s:
                raise ValueError(
                    "event at %.3fs is past duration %.3fs"
                    % (e["t"], duration_s))
    candidates = []
    for ci, change in enumerate(changes):
        for oi, onset in enumerate(onsets):
            offset_ms = (onset["t"] - change["t"]) * 1000.0
            if abs(offset_ms) <= max_pair_ms:
                candidates.append(
                    (abs(offset_ms), ci, oi, offset_ms))
    candidates.sort()
    used_c, used_o, pairs = set(), set(), []
    for _abs, ci, oi, offset_ms in candidates:
        if ci in used_c or oi in used_o:
            continue
        used_c.add(ci)
        used_o.add(oi)
        pairs.append({
            "picture_t": changes[ci]["t"],
            "audio_t": onsets[oi]["t"],
            "offset_ms": round(offset_ms, 3),
            "picture_label": changes[ci]["label"],
            "audio_label": onsets[oi]["label"]})
    pairs.sort(key=lambda p: p["picture_t"])
    unmatched_audio = [onsets[i]
                       for i in range(len(onsets))
                       if i not in used_o]
    unmatched_picture = [changes[i]
                         for i in range(len(changes))
                         if i not in used_c]
    offsets = [p["offset_ms"] for p in pairs]
    if offsets:
        median = statistics.median(offsets)
        mean = statistics.fmean(offsets)
        spread = (statistics.pstdev(offsets)
                  if len(offsets) > 1 else 0.0)
        residual = max(abs(o - median) for o in offsets)
    else:
        median = mean = spread = residual = None
    drift = None
    if len(pairs) >= 2:
        xs = [p["picture_t"] for p in pairs]
        if max(xs) > min(xs):
            mx = statistics.fmean(xs)
            my = statistics.fmean(offsets)
            drift = (sum((x - mx) * (y - my)
                         for x, y in zip(xs, offsets))
                     / sum((x - mx) ** 2 for x in xs))
    total = len(onsets) + len(changes)
    unmatched = (len(unmatched_audio)
                 + len(unmatched_picture))
    measured = {
        "status": "completed",
        "duration_s": duration_s,
        "max_pair_ms": max_pair_ms,
        "onset_count": len(onsets),
        "change_count": len(changes),
        "pair_count": len(pairs),
        "pairs": pairs,
        "unmatched_audio": unmatched_audio,
        "unmatched_picture": unmatched_picture,
        "unmatched_share": round(unmatched / total, 6),
        "median_offset_ms": (round(median, 3)
                             if median is not None
                             else None),
        "mean_offset_ms": (round(mean, 3)
                           if mean is not None else None),
        "spread_ms": (round(spread, 3)
                      if spread is not None else None),
        "max_abs_offset_ms": (round(max(
            abs(o) for o in offsets), 3) if offsets
            else None),
        "drift_ms_per_s": (round(drift, 4)
                           if drift is not None else None),
        "correction_shift_s": (round(-median / 1000.0, 6)
                               if median is not None
                               else None),
        "residual_max_ms": (round(residual, 3)
                            if residual is not None
                            else None),
    }
    canon = {"onsets": onsets, "changes": changes,
             "duration_s": duration_s,
             "max_pair_ms": max_pair_ms,
             "pairs": [[p["picture_t"], p["audio_t"]]
                       for p in pairs]}
    measured["sha256"] = hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()
    return measured


def _declared(bundle):
    """استخرج (label, onsets, changes, duration, window)."""
    if not isinstance(bundle, dict):
        return None, None, None, None, None
    source = bundle.get("source")
    if isinstance(source, dict):
        label = source.get("label") or source.get("name")
        onsets = bundle.get(
            "audio_onsets", source.get("audio_onsets"))
        changes = bundle.get(
            "picture_changes",
            source.get("picture_changes"))
        duration = bundle.get(
            "duration_s", source.get("duration_s"))
        window = bundle.get(
            "max_pair_ms", source.get("max_pair_ms"))
    else:
        label = source
        onsets = bundle.get("audio_onsets")
        changes = bundle.get("picture_changes")
        duration = bundle.get("duration_s")
        window = bundle.get("max_pair_ms")
    if window is None:
        window = AVSYNC_PAIR_WINDOW_MS
    return label, onsets, changes, duration, window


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
    label, onsets, changes, duration, window = \
        _declared(bundle)
    complete = True
    derived = None
    if onsets and changes:
        try:
            derived = av_sync_measure(
                onsets, changes, duration, window)
        except (ValueError, TypeError):
            derived = None
    facts = {
        "pair_count": derived["pair_count"]
        if derived else 0,
        "median_offset_ms": derived["median_offset_ms"]
        if derived else None,
        "drift_ms_per_s": derived["drift_ms_per_s"]
        if derived else None,
        "residual_max_ms": derived["residual_max_ms"]
        if derived else None,
        "unmatched_share": derived["unmatched_share"]
        if derived else None,
        "correction_shift_s":
            derived["correction_shift_s"]
            if derived else None,
        "sha256": measured.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("avsync-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(label or "").strip():
        add("avsync-source-undeclared", "error",
            "event source not declared",
            "declare source (detector + version)",
            "declared")
        complete = False
    if duration is None:
        add("avsync-duration-undeclared", "error",
            "clip duration not declared",
            "declare duration_s", "declared")
        complete = False
    if not onsets:
        add("avsync-onsets-undeclared", "error",
            "no audio onsets declared",
            "declare onset times", "declared")
        complete = False
    if not changes:
        add("avsync-changes-undeclared", "error",
            "no picture changes declared",
            "declare picture-change times", "declared")
        complete = False
    elif onsets and derived is None:
        add("avsync-invalid-input", "error",
            "events invalid or past the declared duration",
            "times >= 0 and inside duration_s", "declared")
        complete = False
    try:
        window_f = float(window)
    except (TypeError, ValueError):
        window_f = -1.0
    if window_f > 350:
        add("avsync-window-loose", "warning",
            "pair window %.0fms is loose; distant events "
            "can pair by accident" % window_f,
            "tighten max_pair_ms toward 250", "pairs")
    if derived is not None:
        if measured.get("pairs") != derived["pairs"] or \
                measured.get("median_offset_ms") != \
                derived["median_offset_ms"]:
            add("avsync-measured-mismatch", "error",
                "shipped measurement is not the pairing "
                "of the declared events",
                "ship av_sync_measure(...) verbatim",
                "output")
        if derived["pair_count"] < AVSYNC_MIN_PAIRS:
            add("avsync-too-few-pairs", "error",
                "only %d paired hit moment(s); sync "
                "cannot be judged" % derived["pair_count"],
                "declare at least %d hit moments"
                % AVSYNC_MIN_PAIRS, "pairs")
        median = derived["median_offset_ms"]
        if median is not None:
            if abs(median) > AVSYNC_OFFSET_MAX_MS:
                add("avsync-offset-large", "error",
                    "median offset %.1fms (sound %s); "
                    "shift audio by %.3fs"
                    % (median,
                       "late" if median > 0 else "early",
                       derived["correction_shift_s"]),
                    "apply correction_shift_s and "
                    "re-measure", "offset")
            elif abs(median) > AVSYNC_OFFSET_WARN_MS:
                add("avsync-offset-noticeable", "warning",
                    "median offset %.1fms is noticeable"
                    % median,
                    "consider the correction shift",
                    "offset")
            residual = derived["residual_max_ms"]
            if residual > AVSYNC_RESIDUAL_MAX_MS:
                add("avsync-residual-large", "error",
                    "worst pair still %.1fms off after "
                    "the median shift" % residual,
                    "a constant shift cannot fix this; "
                    "re-time the hits", "offset")
            elif residual > AVSYNC_RESIDUAL_WARN_MS:
                add("avsync-residual-noticeable",
                    "warning",
                    "worst pair %.1fms off after the "
                    "median shift" % residual,
                    "check that hit moment", "offset")
        drift = derived["drift_ms_per_s"]
        if drift is not None:
            if abs(drift) > AVSYNC_DRIFT_MAX_MS_S:
                add("avsync-drift-large", "error",
                    "offset drifts %.2fms/s across the "
                    "clip" % drift,
                    "sample-rate/clock mismatch; "
                    "resample, do not just shift",
                    "drift")
            elif abs(drift) > AVSYNC_DRIFT_WARN_MS_S:
                add("avsync-drift-noticeable", "warning",
                    "offset drifts %.2fms/s" % drift,
                    "watch longer clips for drift",
                    "drift")
        share = derived["unmatched_share"]
        if share > AVSYNC_UNMATCHED_MAX:
            add("avsync-mostly-unmatched", "error",
                "%.0f%% of events have no partner; the "
                "two tracks are not describing the same "
                "hits" % (100 * share,),
                "fix detection before trusting sync",
                "unmatched")
        elif share > AVSYNC_UNMATCHED_WARN:
            add("avsync-many-unmatched", "warning",
                "%.0f%% of events unmatched"
                % (100 * share,),
                "check the unmatched hits", "unmatched")
        if measured.get("sha256") != derived["sha256"]:
            add("avsync-sha-mismatch", "error",
                "sha256 does not pin events+pairs",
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
        if status not in AVSYNC_STATUSES:
            add("avsync-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("avsync-output-failed", "error",
                "the sync measurement failed",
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
                "code": "avsync-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "avsync-accept-unknown-code",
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


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("avsync bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    label, onsets, changes, duration, window = \
        _declared(bundle)
    measured = dict(bundle.get("measured") or {})
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": label,
            "audio_onsets": onsets,
            "picture_changes": changes,
            "duration_s": duration,
            "max_pair_ms": window,
            "status": bundle.get("status",
                                 measured.get("status")),
            "measured": measured,
            "accepted": accepted}


def avsync_plan(bundle):
    """خطّط بوابة avsync. ``bundle`` هو ``{"film":
    {"name"}, "source": <label>, "audio_onsets": [...],
    "picture_changes": [...], "duration_s": ...,
    "max_pair_ms": 250, "measured": <مخرج
    av_sync_measure>, "status", "accepted": [...]}``.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا (أزواج
    وإزاحة وانجراف وغير مزوَّج وهاش معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "avsync", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "avsync_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "avsync_verified": verified,
        "facts": facts})
    return normalised


def avsync_check(plan):
    """تحقق من قاموس :func:`avsync_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "avsync":
        raise ValueError("not an avsync_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "avsync_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "avsync_verified": verified,
            "facts": facts,
            "coverage": avsync_coverage()}


def avsync_report(plan):
    """نتيجة البوابة + عدّ لكل كود لتشكيل واحد."""
    result = avsync_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = avsync_text(plan)
    return result


def avsync_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = avsync_check(plan)
    lines = ["avsync: %d error(s), %d warning(s), "
             "avsync_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["avsync_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def avsync_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    av_sync_measure تزوّج لحظات الضربة المعلنة وتقيس
    الإزاحة والانجراف؛ كشف البدايات وتغيرات الصورة من
    الوسائط يبقى خارج الوردة ولا يُخترع هنا."""
    pipeline = [
        ("declared", "covered",
         "film, source, duration, events"),
        ("pairs", "covered",
         "one-to-one nearest pairing"),
        ("offset", "covered",
         "median + residual capped"),
        ("drift", "covered",
         "least-squares ms/s capped"),
        ("unmatched", "covered",
         "both sides counted, capped"),
        ("output", "covered",
         "output re-derived, sha"),
    ]
    return {"total": len(AVSYNC_GUARANTEES),
            "enforced": len(AVSYNC_GUARANTEES),
            "guarantees": [g[0] for g in AVSYNC_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {audio_onsets, picture_changes,
    duration_s?, max_pair_ms?, film, source} فيُقاس هنا
    (mode: "measure")؛ بلا قياس وبلا أحداث تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("avsync needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        label, onsets, changes, duration, window = \
            _declared(bundle)
        if not onsets or not changes:
            raise ValueError(
                "avsync needs measured, or "
                "audio_onsets+picture_changes")
        bundle["measured"] = av_sync_measure(
            onsets, changes, duration, window)
        bundle.setdefault("status",
                          bundle["measured"]["status"])
        mode = "measure"
    report = avsync_report(avsync_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["measured"] = bundle["measured"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تزامن الصوت والصورة: زوّج لحظات الضربة "
        "(بدايات صوت مقابل تغيرات صورة) واحدًا لواحد "
        "بجشع عالمي داخل نافذة معلنة، وقِس الإزاحة "
        "الوسيطة بالملي ثانية والانجراف الخطي والباقي "
        "بعد إزاحة التصحيح وغير المزوَّج على الجانبين "
        "بهاش مثبّت — بخلاف cue_mark_audit التي تدقق "
        "علامات الكلمات مقابل الإيقاع، هذه تثبت أن "
        "الصوت يقع على الصورة أصلًا",
        "film{name}, source, audio_onsets[], "
        "picture_changes[], duration_s, max_pair_ms?, "
        "measured? | audio_onsets[] + picture_changes[] "
        "+ duration_s?, accepted?"),
}
