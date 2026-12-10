"""بوابة محاذاة الحضور/الموضع (film.fusealign).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
محاذاة ``presence/placed`` في القلم الحي (نموذج
fusealign-multilingual المدروس فقط؛ لا كود منسوخ ولا أوزان
مضمّنة): المحاذي المشترك صوت/نص لا يُجبر كل كلمة من النص
داخل الصوت — كل كلمة تحمل احتمال حضور ``presence``، ومن
بلغ العتبة فهو موضوع ``placed`` بتوقيته المقيس، ومن دونها
غير موضوع ``unplaced``: لم يُسمع، فتوقيته الخام يُرمى
ويُعلَّم بنافذة مقدَّرة بين جيرانه الموضوعين موسومة
``estimated`` أبدًا لا تُقدَّم كتوقيت مسموع. الترجمة لا
تحمل إلا الكلمات الموضوعة حرفيًا، عبر وحدة الوردة المحلية
``word_caption``.

الفرق عن القدرات القريبة: محاذاة الكلمات تحكم على محاذاة
قسرية كاملة، و``film.word_caption`` تبني ترجمة من توقيتات
جاهزة، وتقطيع الإشارات يقطّع كلمات محاذاة أصلًا؛ هذه تحكم
على أي كلمات النص حاضرة فعلًا في الصوت.

- :func:`presence_align_compile` تجميع كلمات الحضور إلى
  سجلات موضوع/غير موضوع وحقائق مقيسة وترجمة VTT للموضوع
  فقط وهاش sha256 للسجلات القانونية.
- :func:`presence_png_bytes` ورقة خط زمني PNG حتمية.
- البوابة ``fusealign_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, words, duration_s,
  threshold, rendered, status, accepted} بست ضمانات:
  إعلان، حضور، موضع، غير موضوع، ترجمة، ومخرج معاد
  اشتقاقه بهاش مثبّت. الإعفاءات ``accepted`` بكود دقيق +
  سبب مكتوب؛ التحذير وحده يسحب ``fusealign_verified``
  وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: صحة درجات الحضور نفسها عمل المحاذي؛ البوابة تثبت
أن التقسيم والنوافذ المقدَّرة والترجمة والهاش معاد
اشتقاقها من المدخلات المعلنة، لا أن الكلمة سُمعت حقًا.
"""

import hashlib
import io
import json
import math

from .word_caption import word_caption_compile

CAPABILITY = "film.fusealign"

FUSEALIGN_GUARANTEES = (
    ("declared", "film, aligner source and licence declared"),
    ("presence", "every word carries a presence in 0..1 and "
     "the threshold is sane"),
    ("placed", "placed words are ordered, non-overlapping, "
     "inside the audio"),
    ("unplaced", "unplaced words are flagged, estimated only, "
     "never silently timed"),
    ("captions", "captions carry placed words only, verbatim"),
    ("output", "alignment re-derived, sha pinned, done"),
)
FUSEALIGN_STATUSES = ("completed", "failed")
FUSEALIGN_MIN_WORDS = 3
FUSEALIGN_MAX_WORDS = 2000
FUSEALIGN_THRESHOLD_DEFAULT = 0.10
FUSEALIGN_THRESHOLD_MIN = 0.05
FUSEALIGN_THRESHOLD_MAX = 0.30
FUSEALIGN_UNPLACED_WARN = 0.10
FUSEALIGN_UNPLACED_MAX = 0.25
FUSEALIGN_RUN_WARN = 2
FUSEALIGN_RUN_MAX = 4
FUSEALIGN_BORDERLINE_BAND = 0.05
FUSEALIGN_BORDERLINE_WARN = 2
FUSEALIGN_PRESENCE_MEAN_WARN = 0.70

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")


def _number(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if not math.isfinite(out):
        raise ValueError("%s must be finite" % what)
    return out


def _licence_ok(value):
    text = str(value or "").strip().lower()
    return bool(text) and any(
        text == ok or text.startswith(ok + " ")
        or text.startswith(ok + "(")
        for ok in _OK_LICENCES)


def _read_records(words, duration, threshold):
    """تحقق من الكلمات الخام -> سجلات؛ توقيت غير الموضوع
    يُرمى هنا فلا يبقى منه إلا العلم والنافذة المقدَّرة."""
    if not isinstance(words, (list, tuple)) \
            or len(words) < FUSEALIGN_MIN_WORDS:
        raise ValueError("need >=%d words" % FUSEALIGN_MIN_WORDS)
    if len(words) > FUSEALIGN_MAX_WORDS:
        raise ValueError(">%d words (budget)"
                         % FUSEALIGN_MAX_WORDS)
    records, prev_end = [], None
    for index, raw in enumerate(words):
        if not isinstance(raw, dict):
            raise ValueError("word %d must be a dict" % index)
        text = str(raw.get("word", raw.get("text", ""))
                   or "").strip()
        if not text:
            raise ValueError("word %d has no text" % index)
        presence = _number(raw.get("presence"),
                           "word %d presence" % index)
        if not 0.0 <= presence <= 1.0:
            raise ValueError("word %d presence outside 0..1"
                             % index)
        record = {"index": index, "word": text,
                  "presence": round(presence, 4),
                  "placed": presence >= threshold,
                  "start_s": None, "end_s": None,
                  "estimated": False,
                  "estimated_start_s": None,
                  "estimated_end_s": None}
        if record["placed"]:
            start = _number(
                raw.get("start_s", raw.get("start")),
                "word %d start_s" % index)
            end = _number(raw.get("end_s", raw.get("end")),
                          "word %d end_s" % index)
            if start < 0 or end <= start:
                raise ValueError(
                    "placed word %d needs 0<=start<end" % index)
            if end > duration + 0.05:
                raise ValueError(
                    "placed word %d ends past the audio" % index)
            if prev_end is not None and start < prev_end - 1e-9:
                raise ValueError(
                    "placed word %d overlaps/out of order"
                    % index)
            prev_end = end
            record["start_s"] = round(start, 3)
            record["end_s"] = round(end, 3)
        records.append(record)
    if not any(r["placed"] for r in records):
        raise ValueError("no placed words: nothing was heard")
    return records


def _estimate_unplaced(records, duration):
    """نوافذ مقدَّرة لسلاسل غير الموضوع: تُقسَّم بالتساوي
    بين الموضوعين المجاورين أو حافتي الصوت."""
    run, left_edge = [], 0.0

    def flush(run, left, right):
        if not run:
            return
        step = max(right - left, 0.0) / len(run)
        for i, record in enumerate(run):
            record["estimated"] = True
            record["estimated_start_s"] = round(
                left + i * step, 3)
            record["estimated_end_s"] = round(
                left + (i + 1) * step, 3)

    for record in records:
        if record["placed"]:
            flush(run, left_edge, record["start_s"])
            run, left_edge = [], record["end_s"]
        else:
            run.append(record)
    flush(run, left_edge, duration)


def presence_align_compile(words, duration_s,
                           threshold=FUSEALIGN_THRESHOLD_DEFAULT,
                           source=None):
    """جمّع كلمات بدرجات حضور إلى سجلات موضوع/غير موضوع
    + ترجمة للموضوع فقط.

    ``words`` قائمة {word|text, start_s|start, end_s|end,
    presence}؛ الكلمة موضوعة متى بلغ حضورها ``threshold``.
    توقيتات الموضوع يجب أن تكون مرتبة غير متداخلة داخل
    ``duration_s`` (سماح إطار 0.05 ث) وإلا رُفضت — لا
    تثبيت ولا إصلاح ترتيب. توقيتات غير الموضوع تُرمى؛ كل
    سلسلة غير موضوعة تأخذ نافذة مقدَّرة مقسومة بالتساوي
    بين جيرانها الموضوعين (أو حافتي الصوت) موسومة
    ``estimated: True`` وبدايتها/نهايتها None، فلا يخطئها
    لاحقٌ توقيتًا مسموعًا. الترجمة تُجمَّع من الموضوع فقط
    عبر ``word_caption_compile`` المحلية. يرجع العدّات
    والحصة وأطول سلسلة غير موضوعة والكلمات الحدّية
    (حضورها ضمن ±0.05 من العتبة) ومتوسطات الحضور ونص VTT
    وهاش sha256 للسجلات القانونية.
    """
    duration = _number(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    threshold = _number(threshold, "threshold")
    if not 0.0 < threshold < 0.5:
        raise ValueError("threshold must be in (0, 0.5)")
    records = _read_records(words, duration, threshold)
    _estimate_unplaced(records, duration)
    placed = [r for r in records if r["placed"]]
    unplaced = [r for r in records if not r["placed"]]
    longest = current = 0
    for record in records:
        current = 0 if record["placed"] else current + 1
        longest = max(longest, current)
    borderline = [r["word"] for r in records
                  if abs(r["presence"] - threshold)
                  <= FUSEALIGN_BORDERLINE_BAND]
    captions = word_caption_compile(
        [(r["word"], r["start_s"], r["end_s"]) for r in placed])
    canonical = json.dumps(
        {"duration_s": round(duration, 3),
         "threshold": threshold, "records": records},
        sort_keys=True, ensure_ascii=False)
    return {
        "status": "completed",
        "duration_s": round(duration, 3),
        "threshold": threshold,
        "source": source,
        "word_count": len(records),
        "placed_count": len(placed),
        "unplaced_count": len(unplaced),
        "unplaced_share": round(
            len(unplaced) / len(records), 4),
        "unplaced_words": [r["word"] for r in unplaced],
        "longest_unplaced_run": longest,
        "borderline_words": borderline,
        "mean_presence_placed": round(
            sum(r["presence"] for r in placed) / len(placed), 4),
        "mean_presence_unplaced": round(
            sum(r["presence"] for r in unplaced)
            / len(unplaced), 4) if unplaced else None,
        "records": records,
        "captions_vtt": captions["vtt"],
        "caption_word_count": len(placed),
        "sha256": hashlib.sha256(
            canonical.encode("utf-8")).hexdigest(),
    }


def presence_png_bytes(words, duration_s,
                       threshold=FUSEALIGN_THRESHOLD_DEFAULT,
                       source=None):
    """بايتات PNG لورقة خط زمني: صف لكل كلمة، الموضوع شريط
    أخضر مصمت عند توقيته المقيس، وغير الموضوع نافذته
    المقدَّرة حمراء مجوّفة، والحضور نقطة على مسار 0..1 مع
    خط العتبة. حتمية لنفس المدخل."""
    from PIL import Image, ImageDraw
    compiled = presence_align_compile(
        words, duration_s, threshold=threshold, source=source)
    records = compiled["records"]
    width, row_h, top = 900, 34, 56
    height = top + row_h * len(records) + 16
    img = Image.new("RGB", (width, height), (245, 243, 238))
    draw = ImageDraw.Draw(img)
    draw.text((16, 14),
              "presence align: %d placed / %d unplaced "
              "(threshold %.2f)"
              % (compiled["placed_count"],
                 compiled["unplaced_count"], threshold),
              fill=(40, 40, 40))
    x0, x1 = 300, width - 180
    span = max(compiled["duration_s"], 0.001)
    for i, record in enumerate(records):
        y = top + i * row_h
        draw.text((16, y + 8), "%d" % record["index"],
                  fill=(90, 90, 90))
        if record["placed"]:
            bx0 = x0 + (x1 - x0) * record["start_s"] / span
            bx1 = x0 + (x1 - x0) * record["end_s"] / span
            draw.rectangle([bx0, y + 6, max(bx1, bx0 + 3),
                            y + row_h - 8],
                           fill=(46, 140, 67))
        else:
            bx0 = x0 + (x1 - x0) \
                * record["estimated_start_s"] / span
            bx1 = x0 + (x1 - x0) \
                * record["estimated_end_s"] / span
            draw.rectangle([bx0, y + 6, max(bx1, bx0 + 3),
                            y + row_h - 8],
                           outline=(180, 60, 50), width=2)
        px0, px1 = width - 160, width - 24
        draw.line([px0, y + row_h // 2, px1, y + row_h // 2],
                  fill=(190, 190, 190))
        tx = px0 + (px1 - px0) * threshold
        draw.line([tx, y + 4, tx, y + row_h - 6],
                  fill=(180, 60, 50))
        cx = px0 + (px1 - px0) * record["presence"]
        cy = y + row_h // 2
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4],
                     fill=(46, 140, 67) if record["placed"]
                     else (180, 60, 50))
        draw.text((px0, y + 2), "%.2f" % record["presence"],
                  fill=(90, 90, 90))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = d.get("source") if isinstance(d, dict) else None
    source = source if isinstance(source, dict) else {}
    words = d.get("words") if isinstance(d, dict) else None
    duration = d.get("duration_s") if isinstance(d, dict) \
        else None
    threshold = d.get("threshold") if isinstance(d, dict) \
        else None
    if threshold is None:
        threshold = FUSEALIGN_THRESHOLD_DEFAULT
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    facts = {"word_count": rendered.get("word_count"),
             "placed_count": rendered.get("placed_count"),
             "unplaced_count": rendered.get("unplaced_count"),
             "unplaced_share": rendered.get("unplaced_share"),
             "longest_unplaced_run":
                 rendered.get("longest_unplaced_run"),
             "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("fusealign-film-undeclared", "error",
            "film not declared", "declare film.name", "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("fusealign-source-undeclared", "error",
            "aligner source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("fusealign-licence-unknown", "error",
            "aligner licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the aligner",
            "declared")
        complete = False
    words_ok = True
    if not isinstance(words, (list, tuple)) \
            or len(words) < FUSEALIGN_MIN_WORDS:
        add("fusealign-too-few-words", "error",
            "need >=%d words" % FUSEALIGN_MIN_WORDS,
            "align the whole script, presence per word",
            "presence")
        complete = False
        words_ok = False
    if not isinstance(threshold, (int, float)) \
            or isinstance(threshold, bool) \
            or not FUSEALIGN_THRESHOLD_MIN <= threshold \
            <= FUSEALIGN_THRESHOLD_MAX:
        add("fusealign-threshold-insane", "error",
            "threshold %r outside %.2f..%.2f"
            % (threshold, FUSEALIGN_THRESHOLD_MIN,
               FUSEALIGN_THRESHOLD_MAX),
            "presence threshold near 0.10 is the contract",
            "presence")
        complete = False
        words_ok = False
    if words_ok:
        try:
            proof = presence_align_compile(
                words, duration, threshold=threshold,
                source=source)
        except (ValueError, TypeError) as exc:
            proof = None
            text = str(exc)
            if "presence" in text:
                code, guarantee = ("fusealign-presence-invalid",
                                   "presence")
            elif "no placed" in text:
                code, guarantee = ("fusealign-none-placed",
                                   "placed")
            elif "overlaps" in text or "past the audio" in text \
                    or "start<end" in text:
                code, guarantee = ("fusealign-placed-invalid",
                                   "placed")
            else:
                code, guarantee = ("fusealign-invalid-input",
                                   "presence")
            add(code, "error", text,
                "fix the alignment inside the presence "
                "contract", guarantee)
            complete = False
        if proof is not None:
            if rendered.get("sha256") != proof["sha256"]:
                add("fusealign-rendered-mismatch", "error",
                    "shipped alignment is not the re-derived "
                    "presence alignment",
                    "ship presence_align_compile(...) verbatim",
                    "output")
                complete = False
            elif any(rendered.get(key) != proof[key]
                     for key in ("word_count", "placed_count",
                                 "unplaced_count",
                                 "unplaced_share",
                                 "longest_unplaced_run",
                                 "captions_vtt")):
                add("fusealign-measured-mismatch", "error",
                    "shipped alignment facts/captions differ "
                    "from the re-derived measurements",
                    "ship the measured facts verbatim",
                    "captions")
                complete = False
            if proof["unplaced_share"] > FUSEALIGN_UNPLACED_MAX:
                add("fusealign-unplaced-share", "error",
                    "%.0f%% of script words were not heard"
                    % (100 * proof["unplaced_share"]),
                    "the script does not match this audio",
                    "unplaced")
                complete = False
            elif proof["unplaced_share"] \
                    > FUSEALIGN_UNPLACED_WARN:
                add("fusealign-unplaced-share", "warning",
                    "%.0f%% of script words were not heard"
                    % (100 * proof["unplaced_share"]),
                    "check the script against the audio",
                    "unplaced")
            if proof["longest_unplaced_run"] >= FUSEALIGN_RUN_MAX:
                add("fusealign-unplaced-run", "error",
                    "%d consecutive words not heard"
                    % proof["longest_unplaced_run"],
                    "a whole phrase is missing from the audio",
                    "unplaced")
                complete = False
            elif proof["longest_unplaced_run"] \
                    >= FUSEALIGN_RUN_WARN:
                add("fusealign-unplaced-run", "warning",
                    "%d consecutive words not heard"
                    % proof["longest_unplaced_run"],
                    "check that phrase against the audio",
                    "unplaced")
            if len(proof["borderline_words"]) \
                    >= FUSEALIGN_BORDERLINE_WARN:
                add("fusealign-borderline", "warning",
                    "borderline presence: %s"
                    % ", ".join(proof["borderline_words"]),
                    "listen to the borderline words by hand",
                    "presence")
            if proof["mean_presence_placed"] \
                    < FUSEALIGN_PRESENCE_MEAN_WARN:
                add("fusealign-presence-weak", "warning",
                    "mean placed presence %.2f is weak"
                    % proof["mean_presence_placed"],
                    "the aligner barely heard these words",
                    "presence")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in FUSEALIGN_STATUSES:
            add("fusealign-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("fusealign-output-failed", "error",
                "the presence-alignment job failed",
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
                "code": "fusealign-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "fusealign-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised", "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("fusealign bundle must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) \
        else {}
    rendered = dict(d.get("rendered") or {})
    accepted = []
    for a in d.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": d.get("source"),
            "words": d.get("words"),
            "duration_s": d.get("duration_s"),
            "threshold": d.get(
                "threshold", FUSEALIGN_THRESHOLD_DEFAULT),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def fusealign_plan(d):
    """خطّط بوابة محاذاة الحضور/الموضع (نموذج fusealign —
    نموذج فقط). ``d`` هي {"film": {"name"}, "source":
    {"engine", "licence"}, "words": [{word, start_s, end_s,
    presence}], "duration_s", "threshold", "rendered":
    <مخرج presence_align_compile>, "status", "accepted":
    [...]}. الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا
    (تقسيم موضوع/غير موضوع والنوافذ المقدَّرة وترجمة
    الموضوع فقط والهاش معاد اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "fusealign", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "fusealign_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "fusealign_verified": verified,
        "facts": facts})
    return normalised


def fusealign_check(plan):
    """تحقق من قاموس :func:`fusealign_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "fusealign":
        raise ValueError("not a fusealign_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "fusealign_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "fusealign_verified": verified,
            "facts": facts,
            "coverage": fusealign_coverage()}


def fusealign_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = fusealign_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = fusealign_text(plan)
    return result


def fusealign_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = fusealign_check(plan)
    lines = ["fusealign: %d error(s), %d warning(s), "
             "fusealign_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["fusealign_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def fusealign_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    presence_align_compile تقسّم موضوع/غير موضوع عند
    العتبة حقًا، وترمي توقيتات غير الموضوع، وتقدّر
    نوافذها، وتجمّع ترجمة الموضوع فقط؛ صحة درجات الحضور
    نفسها تبقى عمل المحاذي."""
    pipeline = [
        ("declared", "covered", "film and aligner declared"),
        ("presence", "covered",
         "presence 0..1, sane threshold"),
        ("placed", "covered",
         "ordered, non-overlapping, in audio"),
        ("unplaced", "covered",
         "flagged, estimated window only"),
        ("captions", "covered",
         "placed words only, verbatim VTT"),
        ("output", "covered",
         "alignment re-derived, sha pinned"),
    ]
    return {"total": len(FUSEALIGN_GUARANTEES),
            "enforced": len(FUSEALIGN_GUARANTEES),
            "guarantees": [g[0]
                           for g in FUSEALIGN_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words, duration_s, threshold?, film,
    source} فيُجمَّع التجميع هنا (mode: "measure")؛ بلا
    مخرج وبلا كلمات تُحكم الحزمة كما هي (mode:
    "declared") — عمليًا يلزم rendered أو words."""
    if not isinstance(payload, dict):
        raise ValueError("fusealign needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("words"):
            raise ValueError(
                "fusealign needs rendered, or words")
        bundle["rendered"] = presence_align_compile(
            bundle["words"], bundle.get("duration_s"),
            threshold=bundle.get(
                "threshold", FUSEALIGN_THRESHOLD_DEFAULT),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = fusealign_report(fusealign_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة محاذاة الحضور/الموضوع: كل كلمة نص تحمل "
        "احتمال حضور، فمن بلغ العتبة موضوع بتوقيته المقيس "
        "ومن دونها غير موضوع يُعلَّم بنافذة مقدَّرة موسومة "
        "أبدًا لا تُقدَّم كتوقيت مسموع، والترجمة تحمل "
        "الموضوع فقط حرفيًا بهاش مثبّت؛ بخلاف المحاذاة "
        "القسرية، هذه تحكم على أي كلمات النص سُمعت فعلًا",
        "film{name}, source{engine,licence}, words[], "
        "duration_s, threshold?, rendered? | words, "
        "accepted?"),
}
