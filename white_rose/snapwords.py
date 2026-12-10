"""بوابة قصّ يلتصق بالكلمات الكاملة (film.snapwords).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``snap-to-words trim`` في القلم الحي (نموذج moviestar
المدروس فقط، Apache-2.0 بحسب README/PyPI؛ لا كود منسوخ
والمشاركة المستضافة مستبعدة): قصّ تقريبي مكتوب بالأذن
(start/end بالثواني) يكاد دائمًا يقطع كلمة من وسطها.
بتوقيتات كلمات مقيسة يلتصق القصّ بالكلمات الكاملة:
الحدّ داخل كلمة يُبقي الكلمة كلها، والحدّ في وقفة يتحرك
لأقرب كلمة محفوظة، وحشوة صغيرة في الوقفة المحيطة تبقى
— أبدًا داخل كلمة محذوفة. الالتصاق الذي يحرّك حدًّا
أبعد من المعلن يُرفض بدل أن يُخمَّن.

الفرق عن القدرات القريبة: إعادة لقطة/وصل بين لقطات
يلتصق بالوقفات بين المحاولات، وتقسيم التسميات يقطع
كلمات مصطفّة إلى إشارات مقروءة؛ هذه تحكم على مجال قصّ
واحد مطلوب مقابل توقيتات الكلمات.

- :func:`trim_snap_to_words` يلصق المجال بالكلمات
  الكاملة ويرجع المحفوظة/المحذوفة والمجال الملتصق
  والإزاحات المؤشّرة وهوامش الوقفة وتسميات WebVTT
  حرفية معاد أساسها لبداية القصّ وهاش sha256 مثبّت.
- :func:`snapwords_png_bytes` ورقة قصّ PNG: صف لكل كلمة.
- البوابة ``snapwords_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, words, start_s, end_s,
  duration_s, pad_s, max_snap_s, rendered, status,
  accepted} بست ضمانات: إعلان، كلمات، التصاق، هوامش،
  تسميات، ومخرج معاد اشتقاقه بهاش مثبّت. الإعفاءات
  ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير وحده
  يسحب ``snapwords_verified`` وبالتالي الجاهزية، حتى
  لو أُعفي.

حد صريح: صحة توقيتات الكلمات نفسها تبقى عمل المصطفّ
(aligner)؛ البوابة تثبت أن القصّ المشحون هو المعاد
اشتقاقه من التوقيتات المعلنة وأنه لا يقطع كلمة.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.snapwords"

SNAPWORDS_GUARANTEES = (
    ("declared", "film, trim source and licence declared"),
    ("words", "word timings ordered, inside the audio"),
    ("snap", "boundaries land on whole words, never "
     "through one, and never move farther than declared"),
    ("margins", "pad kept into the pause only, never "
     "into a dropped word"),
    ("captions", "kept words verbatim, rebased to the trim"),
    ("output", "trim re-derived, sha pinned, done"),
)
SNAPWORDS_STATUSES = ("completed", "failed")
SNAPWORDS_MIN_WORDS = 3
SNAPWORDS_MAX_WORDS = 2000
SNAPWORDS_PAD_DEFAULT = 0.04
SNAPWORDS_PAD_MAX = 0.25
SNAPWORDS_MAX_SNAP_DEFAULT = 0.60
SNAPWORDS_SHIFT_WARN = 0.35
SNAPWORDS_KEPT_SHARE_WARN = 0.40

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")

# تجميع تسميات الكلمات المحفوظة: إشارة واحدة ما لم تتجاوز
# ست كلمات أو ثلاث ثوانٍ أو فجوة تنفّس 0.8 ثانية.
_CUE_MAX_WORDS = 6
_CUE_MAX_DURATION_S = 3.0
_CUE_MAX_GAP_S = 0.8


def _num(value, what):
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


def _stamp(seconds):
    ms = int(round(max(0.0, float(seconds)) * 1000))
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    secs, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d.%03d" % (hours, minutes, secs, ms)


def _captions_vtt(kept, snapped_start):
    """WebVTT حرفي للكلمات المحفوظة معادًا أساسه لبداية
    القصّ الملتصقة، بتوقيت داخلي لكل كلمة بعد الأولى."""
    rebased = [(r["word"],
                round(r["start_s"] - snapped_start, 3),
                round(r["end_s"] - snapped_start, 3))
               for r in kept]
    cues, current = [], []
    for word, start, end in rebased:
        if current and (
                len(current) >= _CUE_MAX_WORDS
                or end - current[0][1] > _CUE_MAX_DURATION_S
                or start - current[-1][2] > _CUE_MAX_GAP_S):
            cues.append(current)
            current = []
        current.append((word, start, end))
    if current:
        cues.append(current)
    lines = ["WEBVTT", ""]
    for cue in cues:
        lines.append("%s --> %s"
                     % (_stamp(cue[0][1]), _stamp(cue[-1][2])))
        parts = []
        for j, (word, start, _end) in enumerate(cue):
            if j:
                parts.append("<%s>" % _stamp(start))
            parts.append(word)
        lines.append(" ".join(parts))
        lines.append("")
    return "\n".join(lines)


def _read_words(words, duration):
    records, prev_end = [], None
    for index, raw in enumerate(words):
        if not isinstance(raw, dict):
            raise ValueError("word %d must be a dict" % index)
        text = str(raw.get("word", raw.get("text", ""))
                   or "").strip()
        if not text:
            raise ValueError("word %d has no text" % index)
        start = _num(raw.get("start_s", raw.get("start")),
                     "word %d start_s" % index)
        end = _num(raw.get("end_s", raw.get("end")),
                   "word %d end_s" % index)
        if start < 0 or end <= start:
            raise ValueError(
                "word %d needs 0<=start<end" % index)
        if duration is not None and end > duration + 0.05:
            raise ValueError(
                "word %d ends past the audio" % index)
        if prev_end is not None and start < prev_end - 1e-9:
            raise ValueError(
                "word %d overlaps/out of order" % index)
        prev_end = end
        records.append({"index": index, "word": text,
                        "start_s": round(start, 3),
                        "end_s": round(end, 3)})
    return records


def trim_snap_to_words(words, start_s, end_s, duration_s=None,
                       pad_s=SNAPWORDS_PAD_DEFAULT,
                       max_snap_s=SNAPWORDS_MAX_SNAP_DEFAULT,
                       source=None):
    """الصق مجال قصّ تقريبي بكلمات مؤقّتة كاملة.

    ``words`` هي [{word|text, start_s|start, end_s|end}]
    مرتبة وغير متداخلة. الكلمات المتداخلة مع المجال
    المطلوب [start_s, end_s] تُحفظ كاملة — حدّ يمرّ
    بكلمة لا يقطعها أبدًا. البداية الملتصقة بداية أول
    كلمة محفوظة ناقص ``pad_s`` مقصوصة عند نهاية الكلمة
    المحذوفة السابقة (أو 0)؛ والنهاية الملتصقة نهاية
    آخر كلمة محفوظة زائد ``pad_s`` مقصوصة عند بداية
    الكلمة المحذوفة التالية (أو ``duration_s``). إن حرّك
    أي حدّ أكثر من ``max_snap_s`` رُفض القصّ (استثناء)
    بدل تخمينه. يرجع الكلمات المحفوظة/المحذوفة والمجال
    الملتصق والإزاحات المؤشّرة وهوامش الوقفة وتسميات
    WebVTT حرفية للكلمات المحفوظة معادًا أساسها للبداية
    الملتصقة وهاش sha256 مثبّت.
    """
    if not isinstance(words, (list, tuple)) \
            or len(words) < SNAPWORDS_MIN_WORDS:
        raise ValueError("need >=%d words"
                         % SNAPWORDS_MIN_WORDS)
    if len(words) > SNAPWORDS_MAX_WORDS:
        raise ValueError(">%d words (budget)"
                         % SNAPWORDS_MAX_WORDS)
    req_start = _num(start_s, "start_s")
    req_end = _num(end_s, "end_s")
    pad = _num(pad_s, "pad_s")
    max_snap = _num(max_snap_s, "max_snap_s")
    if not 0.0 <= pad <= SNAPWORDS_PAD_MAX:
        raise ValueError("pad_s must be 0..%.2f"
                         % SNAPWORDS_PAD_MAX)
    if not 0.05 <= max_snap <= 2.0:
        raise ValueError("max_snap_s must be 0.05..2.0")
    duration = None
    if duration_s is not None:
        duration = _num(duration_s, "duration_s")
        if duration <= 0:
            raise ValueError("duration_s must be positive")
    records = _read_words(words, duration)
    limit = duration if duration is not None \
        else records[-1]["end_s"]
    if req_start < 0 or req_end <= req_start \
            or req_end > limit + 0.05:
        raise ValueError(
            "trim needs 0<=start<end inside the audio")
    kept = [r for r in records
            if r["end_s"] > req_start + 1e-9
            and r["start_s"] < req_end - 1e-9]
    if not kept:
        raise ValueError(
            "no words inside the requested trim "
            "%.3f..%.3f" % (req_start, req_end))
    first, last = kept[0], kept[-1]
    before = records[:first["index"]]
    after = records[last["index"] + 1:]
    floor = before[-1]["end_s"] if before else 0.0
    ceiling = after[0]["start_s"] if after else limit
    snapped_start = max(floor, first["start_s"] - pad)
    snapped_end = min(ceiling, last["end_s"] + pad)
    start_shift = snapped_start - req_start
    end_shift = snapped_end - req_end
    if abs(start_shift) > max_snap + 1e-9 \
            or abs(end_shift) > max_snap + 1e-9:
        raise ValueError(
            "snap too far: start moves %+.3fs, end moves "
            "%+.3fs (max %.2fs); declare the trim closer "
            "to the words" % (start_shift, end_shift,
                              max_snap))
    canonical = json.dumps(
        {"records": records, "req": [req_start, req_end],
         "pad_s": pad, "max_snap_s": max_snap,
         "snapped": [round(snapped_start, 3),
                     round(snapped_end, 3)]},
        sort_keys=True, ensure_ascii=False)
    return {
        "status": "completed",
        "duration_s": (round(duration, 3)
                       if duration is not None else None),
        "source": source,
        "word_count": len(records),
        "requested_start_s": round(req_start, 3),
        "requested_end_s": round(req_end, 3),
        "snapped_start_s": round(snapped_start, 3),
        "snapped_end_s": round(snapped_end, 3),
        "trim_duration_s": round(snapped_end
                                 - snapped_start, 3),
        "start_shift_s": round(start_shift, 3),
        "end_shift_s": round(end_shift, 3),
        "max_abs_shift_s": round(max(abs(start_shift),
                                     abs(end_shift)), 3),
        "pad_s": pad,
        "max_snap_s": max_snap,
        "lead_margin_s": round(first["start_s"]
                               - snapped_start, 3),
        "tail_margin_s": round(snapped_end
                               - last["end_s"], 3),
        "cut_through_start": bool(
            first["start_s"] < req_start < first["end_s"]),
        "cut_through_end": bool(
            last["start_s"] < req_end < last["end_s"]),
        "kept_count": len(kept),
        "kept_share": round(len(kept) / len(records), 4),
        "kept_words": [r["word"] for r in kept],
        "kept_text": " ".join(r["word"] for r in kept),
        "dropped_before": [r["word"] for r in before],
        "dropped_after": [r["word"] for r in after],
        "captions_vtt": _captions_vtt(kept, snapped_start),
        "sha256": hashlib.sha256(
            canonical.encode("utf-8")).hexdigest(),
    }


def snapwords_png_bytes(words, start_s, end_s,
                        duration_s=None,
                        pad_s=SNAPWORDS_PAD_DEFAULT,
                        max_snap_s=SNAPWORDS_MAX_SNAP_DEFAULT,
                        source=None):
    """بايتات PNG لورقة القصّ: صف لكل كلمة (المحفوظة
    خضراء والمحذوفة رمادية) عند زمنها المقيس، والمجال
    المطلوب بإطار برتقالي والملتصق بأخضر. حتمية لنفس
    الإدخال."""
    from PIL import Image, ImageDraw
    compiled = trim_snap_to_words(
        words, start_s, end_s, duration_s=duration_s,
        pad_s=pad_s, max_snap_s=max_snap_s, source=source)
    kept = set(compiled["kept_words"])
    width, row_h, top = 900, 34, 56
    height = top + row_h * len(words) + 16
    img = Image.new("RGB", (width, height), (245, 243, 238))
    draw = ImageDraw.Draw(img)
    draw.text((16, 14),
              "snap-to-words trim: kept %d/%d words, "
              "%.3f..%.3fs (shift %+.3f/%+.3f)"
              % (compiled["kept_count"],
                 compiled["word_count"],
                 compiled["snapped_start_s"],
                 compiled["snapped_end_s"],
                 compiled["start_shift_s"],
                 compiled["end_shift_s"]),
              fill=(40, 40, 40))
    span = max(compiled["duration_s"]
               or compiled["snapped_end_s"], 0.001)
    x0, x1 = 90, width - 170

    def x_at(t):
        return x0 + (x1 - x0) * t / span

    for i, raw in enumerate(words):
        text = str(raw.get("word", raw.get("text", "")))
        start = float(raw.get("start_s", raw.get("start")))
        end = float(raw.get("end_s", raw.get("end")))
        y = top + i * row_h
        inside = (text in kept
                  and compiled["snapped_start_s"] <= start
                  and end <= compiled["snapped_end_s"])
        draw.text((16, y + 8), "%d" % i, fill=(90, 90, 90))
        draw.rectangle(
            [x_at(start), y + 6,
             max(x_at(end), x_at(start) + 3), y + row_h - 8],
            fill=(46, 140, 67) if inside else (170, 170, 170))
        draw.text((width - 150, y + 8), text[:18],
                  fill=(40, 40, 40))
    for t, colour in (
            (compiled["requested_start_s"], (214, 130, 40)),
            (compiled["requested_end_s"], (214, 130, 40)),
            (compiled["snapped_start_s"], (46, 140, 67)),
            (compiled["snapped_end_s"], (46, 140, 67))):
        draw.line([x_at(t), top - 6, x_at(t), height - 10],
                  fill=colour, width=2)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _collect(d):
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
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    facts = {"kept_count": rendered.get("kept_count"),
             "snapped_start_s":
                 rendered.get("snapped_start_s"),
             "snapped_end_s": rendered.get("snapped_end_s"),
             "max_abs_shift_s":
                 rendered.get("max_abs_shift_s"),
             "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("snapwords-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("snapwords-source-undeclared", "error",
            "trim source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("snapwords-licence-unknown", "error",
            "trim licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the trimmer",
            "declared")
        complete = False
    words_ok = True
    if not isinstance(words, (list, tuple)) \
            or len(words) < SNAPWORDS_MIN_WORDS:
        add("snapwords-too-few-words", "error",
            "need >=%d words" % SNAPWORDS_MIN_WORDS,
            "snap against the whole word timing track",
            "words")
        complete = False
        words_ok = False
    if words_ok:
        try:
            proof = trim_snap_to_words(
                words, d.get("start_s"), d.get("end_s"),
                duration_s=d.get("duration_s"),
                pad_s=d.get("pad_s", SNAPWORDS_PAD_DEFAULT),
                max_snap_s=d.get(
                    "max_snap_s", SNAPWORDS_MAX_SNAP_DEFAULT),
                source=source)
        except (ValueError, TypeError) as exc:
            proof = None
            text = str(exc)
            if "snap too far" in text:
                code, guarantee = ("snapwords-snap-too-far",
                                   "snap")
            elif "no words inside" in text:
                code, guarantee = ("snapwords-no-words",
                                   "snap")
            else:
                code, guarantee = ("snapwords-invalid-input",
                                   "words")
            add(code, "error", text,
                "fix the trim inside the snap-to-words "
                "contract", guarantee)
            complete = False
        if proof is not None:
            if rendered.get("sha256") != proof["sha256"]:
                add("snapwords-rendered-mismatch", "error",
                    "shipped trim is not the re-derived "
                    "snap-to-words trim",
                    "ship trim_snap_to_words(...) verbatim",
                    "output")
                complete = False
            elif any(rendered.get(key) != proof[key]
                     for key in ("kept_count", "kept_words",
                                 "snapped_start_s",
                                 "snapped_end_s",
                                 "lead_margin_s",
                                 "tail_margin_s",
                                 "captions_vtt")):
                add("snapwords-measured-mismatch", "error",
                    "shipped trim facts/captions differ "
                    "from the re-derived measurements",
                    "ship the measured facts verbatim",
                    "captions")
                complete = False
            if proof["kept_count"] < 2:
                add("snapwords-trim-too-short", "error",
                    "trim keeps only %d word(s)"
                    % proof["kept_count"],
                    "a one-word trim is a cut, not a clip",
                    "snap")
                complete = False
            if proof["max_abs_shift_s"] > SNAPWORDS_SHIFT_WARN:
                add("snapwords-large-shift", "warning",
                    "a boundary moved %.3fs to reach a "
                    "whole word" % proof["max_abs_shift_s"],
                    "check the rough trim was typed "
                    "against the right moment", "snap")
            if proof["lead_margin_s"] < 0.01 \
                    or proof["tail_margin_s"] < 0.01:
                add("snapwords-tight-margin", "warning",
                    "pad clipped to %.3f/%.3fs by the "
                    "neighbouring word"
                    % (proof["lead_margin_s"],
                       proof["tail_margin_s"]),
                    "the kept word starts/ends hard "
                    "against its neighbour", "margins")
            if proof["kept_share"] \
                    < SNAPWORDS_KEPT_SHARE_WARN:
                add("snapwords-mostly-dropped", "warning",
                    "trim keeps only %.0f%% of the words"
                    % (100 * proof["kept_share"]),
                    "check most of the take is really "
                    "meant to go", "snap")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in SNAPWORDS_STATUSES:
            add("snapwords-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("snapwords-output-failed", "error",
                "the snap-to-words trim job failed",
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
                "code": "snapwords-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "snapwords-accept-unknown-code",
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
    raw, complete, verified, facts = _collect(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("snapwords bundle must be a dict")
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
            "start_s": d.get("start_s"),
            "end_s": d.get("end_s"),
            "duration_s": d.get("duration_s"),
            "pad_s": d.get("pad_s", SNAPWORDS_PAD_DEFAULT),
            "max_snap_s": d.get(
                "max_snap_s", SNAPWORDS_MAX_SNAP_DEFAULT),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def snapwords_plan(d):
    """خطّط بوابة قصّ الالتصاق بالكلمات (نموذج moviestar —
    نموذج فقط). ``d`` هي {"film": {"name"}, "source":
    {"engine", "licence"}, "words": [{word, start_s,
    end_s}], "start_s", "end_s", "duration_s", "pad_s",
    "max_snap_s", "rendered": <مخرج trim_snap_to_words>,
    "status", "accepted": [...]}. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا (كلمات كاملة وهوامش وقفة
    وتسميات حرفية معاد أساسها وهاش معاد اشتقاقه)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "snapwords", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "snapwords_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "snapwords_verified": verified,
        "facts": facts})
    return normalised


def snapwords_check(plan):
    """تحقق من قاموس :func:`snapwords_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "snapwords":
        raise ValueError("not a snapwords_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "snapwords_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "snapwords_verified": verified,
            "facts": facts,
            "coverage": snapwords_coverage()}


def snapwords_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = snapwords_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = snapwords_text(plan)
    return result


def snapwords_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = snapwords_check(plan)
    lines = ["snapwords: %d error(s), %d warning(s), "
             "snapwords_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["snapwords_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def snapwords_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    trim_snap_to_words يُبقي كلمات كاملة حقًا، ويحشو في
    الوقفة فقط، ويرفض الالتصاقات البعيدة، ويجمّع تسميات
    حرفية معاد أساسها؛ صحة توقيتات الكلمات نفسها تبقى
    عمل المصطفّ."""
    pipeline = [
        ("declared", "covered", "film and trimmer declared"),
        ("words", "covered",
         "ordered timings inside audio"),
        ("snap", "covered",
         "whole words, far snaps refused"),
        ("margins", "covered", "pad into pause only"),
        ("captions", "covered",
         "kept words verbatim, rebased"),
        ("output", "covered", "trim re-derived, sha pinned"),
    ]
    return {"total": len(SNAPWORDS_GUARANTEES),
            "enforced": len(SNAPWORDS_GUARANTEES),
            "guarantees": [g[0]
                           for g in SNAPWORDS_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words, start_s, end_s, duration_s?,
    pad_s?, max_snap_s?, film, source} فيُلصق القصّ هنا
    (mode: "measure")؛ بلا مخرج وبلا كلمات تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("snapwords needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("words"):
            raise ValueError(
                "snapwords needs rendered, or words")
        bundle["rendered"] = trim_snap_to_words(
            bundle["words"], bundle.get("start_s"),
            bundle.get("end_s"),
            duration_s=bundle.get("duration_s"),
            pad_s=bundle.get("pad_s", SNAPWORDS_PAD_DEFAULT),
            max_snap_s=bundle.get(
                "max_snap_s", SNAPWORDS_MAX_SNAP_DEFAULT),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = snapwords_report(snapwords_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قصّ يلتصق بالكلمات الكاملة: قصّ تقريبي "
        "مكتوب بالأذن يُلصق بتوقيتات كلمات مقيسة فلا يقطع "
        "كلمة أبدًا، وحشوة صغيرة تبقى في الوقفة فقط لا "
        "داخل كلمة محذوفة، والالتصاق البعيد يُرفض بدل "
        "تخمينه، وتسميات WebVTT حرفية للكلمات المحفوظة "
        "معاد أساسها لبداية القصّ وهاش مثبّت؛ بخلاف وصل "
        "المحاولات وتقسيم التسميات، هذه تحكم على مجال "
        "قصّ واحد مقابل توقيتات الكلمات",
        "film{name}, source{engine,licence}, words[], "
        "start_s, end_s, duration_s?, pad_s?, max_snap_s?, "
        "rendered? | words+start_s+end_s, accepted?"),
}
