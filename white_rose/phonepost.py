"""بوابة التوقيت من احتمالات الفونيمات وVAD (film.phonepost).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``phonepost`` في القلم الحي (نموذج wakephonehubert المدروس
فقط — Apache-2.0 بحسب بطاقته؛ لا كود ولا أوزان منسوخة):
مستخرج خصائص بثّي صغير يبثّ كل 20ms احتمال كلام نشط
(VAD) واحتمالات فونيمات IPA، فيصلح محاذيًا زمنيًا أوليًا
رخيصًا محليًا لتوقيت الدعاء/الكلمات، ولا يصلح مصدر نص
أبدًا (بطاقته نفسها تعلن خطأ فونيمات عاليًا وتأخر إخراج
نحو 100ms).

الفرق عن القدرات القريبة: ``vad_gate`` يقطع الكلام من
طاقة العينات الخام، و``phoneme_timing`` يتنبأ بتوقيت
الفونيمات من النص؛ هذه تجمّع قياسات لكل إطار — VAD
واحتمالات فونيمات — إلى مقاطع كلام وجريانات فونيمات
مصححة التأخر، وتحكم عليها. لم تُبنَ على أيٍّ منهما لأن
دلالة الإدخال مختلفة (قياس لكل إطار، لا صوت خام ولا نص).

- :func:`phonepost_compile` تتحقق من الإطارات (احتمالات
  في المدى، كتلة الاحتمالات لا تتجاوز 1، ميزانيات ترفض)،
  تقطع الكلام بتباطؤ VAD (تشغيل >= 0.60، إطفاء < 0.40)
  مع إسقاط الجريانات القصيرة ودمج الفجوات القصيرة —
  وكلاهما معدود لا مخفي — تطرح التأخر المعلن من كل طابع
  زمني، وتطوي الفونيم الأعلى احتمالًا داخل الكلام فقط
  في جريانات، والإطار الضعيف يُعلَّم «?» غير مؤكد ولا
  يُخترع له فونيم. ليست نصًا مفرّغًا: ``is_transcript``
  دائمًا False.
- :func:`phonepost_png_bytes` ورقة خط زمني PNG.
- البوابة ``phonepost_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, frames, frame_ms,
  lag_ms, rendered, status, accepted} بست ضمانات: إعلان،
  إطارات، مقاطع، فونيمات، صدق، ومخرج معاد اشتقاقه بهاش
  مثبّت. ادعاء أن هذا نص مفرّغ يُرفض؛ نسبة عدم اليقين
  ومعدل خطأ الفونيمات المعلن (PER) يقيسان حد الثقة.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``phonepost_verified`` وبالتالي الجاهزية،
  حتى لو أُعفي.

حد صريح: صدق الاحتمالات نفسها عمل المستخرج، محكوم
بمعدل خطئه المعلن؛ البوابة تثبت أن المسار المشحون هو
المعاد اشتقاقه وأن حدوده معلنة، ولا تحوّل الفونيمات
إلى نص أبدًا — الكلمات من النص المعتمد.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.phonepost"

PHONEPOST_GUARANTEES = (
    ("declared", "film, featurizer source and licence "
     "declared, lag/PER provenance recorded"),
    ("frames", "per-frame VAD + phone posteriors valid, "
     "posterior mass never over 1, budgets refuse"),
    ("segments", "speech cut by VAD hysteresis, short "
     "runs/gaps handled openly, lag corrected"),
    ("phones", "phone runs from argmax inside speech "
     "only, weak frames uncertain, never invented"),
    ("honesty", "uncertain share, entropy and error-rate "
     "caveat measured; never a transcript"),
    ("output", "segments + phone runs re-derived, sha "
     "pinned, done"),
)
PHONEPOST_STATUSES = ("completed", "failed")
PHONEPOST_MIN_FRAMES = 25
PHONEPOST_MAX_FRAMES = 18000
PHONEPOST_MAX_PHONES = 32
PHONEPOST_UNCERTAIN_MAX = 0.60
PHONEPOST_UNCERTAIN_WARN = 0.30
PHONEPOST_LAG_WARN_MS = 150.0
PHONEPOST_PER_WARN = 40.0

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")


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


def _clean_frames(frames):
    """تحقق من الإطارات الخام ونظّفها: VAD واحتمالات في
    0..1، رموز قصيرة غير فارغة، كتلة لا تتجاوز 1،
    واحتمال الصفر يُسقط؛ التقريب لست خانات."""
    if not isinstance(frames, (list, tuple)) or not frames:
        raise ValueError("frames must be a non-empty list")
    if len(frames) > PHONEPOST_MAX_FRAMES:
        raise ValueError("frames %d over the %d budget"
                         % (len(frames),
                            PHONEPOST_MAX_FRAMES))
    cleaned = []
    for i, frame in enumerate(frames):
        if not isinstance(frame, dict):
            raise ValueError("frame %d must be a dict" % i)
        vad = _num(frame.get("vad"), "frame %d vad" % i)
        if vad < 0.0 or vad > 1.0:
            raise ValueError("frame %d vad %.3f outside "
                             "0..1" % (i, vad))
        phones = frame.get("phones") or {}
        if not isinstance(phones, dict):
            raise ValueError("frame %d phones must be a "
                             "dict" % i)
        if len(phones) > PHONEPOST_MAX_PHONES:
            raise ValueError("frame %d phones %d over the "
                             "%d budget"
                             % (i, len(phones),
                                PHONEPOST_MAX_PHONES))
        kept = {}
        for symbol, prob in phones.items():
            if not isinstance(symbol, str) \
                    or not symbol.strip() \
                    or len(symbol) > 8:
                raise ValueError("frame %d phone symbol "
                                 "%r invalid" % (i, symbol))
            p = _num(prob, "frame %d phone %r" % (i, symbol))
            if p < 0.0 or p > 1.0:
                raise ValueError("frame %d phone %r prob "
                                 "%.3f outside 0..1"
                                 % (i, symbol, p))
            if p > 0.0:
                kept[symbol] = round(p, 6)
        mass = sum(kept.values())
        if mass > 1.001:
            raise ValueError("frame %d posterior mass "
                             "%.3f over 1" % (i, mass))
        cleaned.append({"vad": round(vad, 6), "phones": kept})
    return cleaned


def _speech_spans(clean, vad_on, vad_off,
                  min_speech_frames, merge_gap_frames):
    """مقاطع الكلام [lo, hi) بتباطؤ VAD، ثم إسقاط القصير
    ودمج الفجوات القصيرة؛ يرجع (المقاطع، المسقَط، المدمج)."""
    raw, start = [], None
    for i, frame in enumerate(clean):
        if start is None:
            if frame["vad"] >= vad_on:
                start = i
        elif frame["vad"] < vad_off:
            raw.append((start, i))
            start = None
    if start is not None:
        raw.append((start, len(clean)))
    floor = max(1, min_speech_frames)
    kept = [[lo, hi] for lo, hi in raw if hi - lo >= floor]
    dropped = len(raw) - len(kept)
    spans, merged_gaps = [], 0
    for lo, hi in kept:
        if spans and lo - spans[-1][1] <= merge_gap_frames:
            spans[-1][1] = hi
            merged_gaps += 1
        else:
            spans.append([lo, hi])
    return spans, dropped, merged_gaps


def phonepost_compile(frames, frame_ms=20.0, lag_ms=0.0,
                      vad_on=0.60, vad_off=0.40,
                      min_speech_frames=3,
                      merge_gap_frames=5,
                      min_phone_prob=0.30, source=None):
    """جمّع VAD واحتمالات فونيمات لكل إطار إلى مقاطع كلام
    وجريانات فونيمات مصححة التأخر.

    ``frames``: [{vad: 0..1, phones: {ipa: prob}}] بخطوة
    ثابتة ``frame_ms`` (‏20ms = ‏50fps في النموذج).
    ``lag_ms`` تأخر إخراج المستخرج المعلن، يُطرح من كل
    طابع زمني (ولا ينزل تحت الصفر). الكلام بتباطؤ VAD؛
    الجريانات الأقصر من ``min_speech_frames`` تُسقط
    والفجوات حتى ``merge_gap_frames`` تُدمج، وكلاهما
    معدود في المخرج. جريانات الفونيمات هي الفونيم الأعلى
    احتمالًا متتاليًا داخل الكلام فقط (التعادل يحسمه
    الرمز الأكبر معجميًا)؛ إطار أفضل فونيماته تحت
    ``min_phone_prob`` أو بلا فونيمات غير مؤكد «?» ولا
    يُخمَّن أبدًا. هذا محاذٍ زمني أولي، لا نص مفرّغ.
    """
    frame_ms = _num(frame_ms, "frame_ms")
    lag_ms = _num(lag_ms, "lag_ms")
    vad_on = _num(vad_on, "vad_on")
    vad_off = _num(vad_off, "vad_off")
    min_phone_prob = _num(min_phone_prob, "min_phone_prob")
    if frame_ms <= 0 or frame_ms > 1000:
        raise ValueError("frame_ms %.3f outside 0..1000"
                         % frame_ms)
    if lag_ms < 0 or lag_ms > 5000:
        raise ValueError("lag_ms %.3f outside 0..5000"
                         % lag_ms)
    if not 0.0 <= vad_off < vad_on <= 1.0:
        raise ValueError("need 0 <= vad_off < vad_on <= 1")
    if not 0.0 < min_phone_prob <= 1.0:
        raise ValueError("min_phone_prob outside 0..1")
    for name, value in (("min_speech_frames",
                         min_speech_frames),
                        ("merge_gap_frames",
                         merge_gap_frames)):
        if isinstance(value, bool) \
                or not isinstance(value, int) or value < 0:
            raise ValueError("%s must be an int >= 0" % name)
    clean = _clean_frames(frames)
    frame_s = frame_ms / 1000.0
    lag_s = lag_ms / 1000.0

    def stamp(index):
        return round(max(0.0, index * frame_s - lag_s), 3)

    spans, dropped, merged_gaps = _speech_spans(
        clean, vad_on, vad_off,
        min_speech_frames, merge_gap_frames)
    segments = [{"start_s": stamp(lo), "end_s": stamp(hi),
                 "start_frame": lo, "end_frame": hi,
                 "frames": hi - lo}
                for lo, hi in spans]
    runs, uncertain = [], 0
    top_probs, entropies, vad_speech = [], [], []
    inventory = {}
    for lo, hi in spans:
        current = None
        for i in range(lo, hi):
            frame = clean[i]
            vad_speech.append(frame["vad"])
            phones = frame["phones"]
            if phones:
                symbol, prob = max(
                    phones.items(),
                    key=lambda kv: (kv[1], kv[0]))
                top_probs.append(prob)
                entropies.append(-sum(
                    p * math.log(p) for p in phones.values()
                    if p > 0))
            else:
                symbol, prob = None, 0.0
            if symbol is None or prob < min_phone_prob:
                label = "?"
                uncertain += 1
            else:
                label = symbol
                inventory[label] = \
                    inventory.get(label, 0) + 1
            if current is not None \
                    and current["phone"] == label \
                    and current["end_frame"] == i:
                current["end_frame"] = i + 1
                current["frames"] += 1
                current["prob_sum"] += prob
            else:
                if current is not None:
                    runs.append(current)
                current = {"phone": label,
                           "start_frame": i,
                           "end_frame": i + 1,
                           "frames": 1, "prob_sum": prob}
        if current is not None:
            runs.append(current)
    phone_runs = [{
        "phone": r["phone"],
        "start_s": stamp(r["start_frame"]),
        "end_s": stamp(r["end_frame"]),
        "start_frame": r["start_frame"],
        "end_frame": r["end_frame"],
        "frames": r["frames"],
        "mean_prob": round(r["prob_sum"] / r["frames"], 4),
    } for r in runs]
    speech_frames = sum(hi - lo for lo, hi in spans)

    def mean(values):
        return round(sum(values) / len(values), 4) \
            if values else 0.0

    out = {
        "frame_count": len(clean),
        "frame_ms": frame_ms,
        "lag_ms": lag_ms,
        "duration_s": round(len(clean) * frame_s, 3),
        "speech_frames": speech_frames,
        "speech_share": round(
            speech_frames / len(clean), 4) if clean else 0.0,
        "segment_count": len(segments),
        "segments": segments,
        "phone_runs": phone_runs,
        "phone_inventory": dict(sorted(
            inventory.items(),
            key=lambda kv: (-kv[1], kv[0]))),
        "uncertain_frames": uncertain,
        "uncertain_share": round(
            uncertain / speech_frames, 4)
        if speech_frames else 0.0,
        "mean_top_prob": mean(top_probs),
        "mean_entropy": mean(entropies),
        "mean_vad_speech": mean(vad_speech),
        "dropped_short_runs": dropped,
        "merged_gaps": merged_gaps,
        "is_transcript": False,
        "source": dict(source) if isinstance(source, dict)
        else {},
        "status": "completed",
    }
    payload = {k: v for k, v in out.items() if k != "status"}
    out["sha256"] = hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return out


def phonepost_png_bytes(frames, **kwargs):
    """ورقة خط زمني PNG: أعمدة VAD لكل إطار، مقاطع الكلام،
    وجريانات الفونيمات («?» بالأحمر) من نفس إدخال
    :func:`phonepost_compile`؛ حتمية لنفس الإدخال."""
    from PIL import Image, ImageDraw
    compiled = phonepost_compile(frames, **kwargs)
    clean = _clean_frames(frames)
    width, height = 960, 360
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    left, right = 40, width - 20
    span = max(1, len(clean))

    def x_at(index):
        return left + (right - left) * index / span

    draw.text((left, 12),
              "phonepost: %d frames, %d segment(s), "
              "speech %.0f%%, uncertain %.0f%%, lag %.0fms"
              % (compiled["frame_count"],
                 compiled["segment_count"],
                 100 * compiled["speech_share"],
                 100 * compiled["uncertain_share"],
                 compiled["lag_ms"]),
              fill=(235, 235, 240))
    for i, frame in enumerate(clean):
        h = 110 * frame["vad"]
        colour = (90, 200, 140) if frame["vad"] >= 0.6 \
            else (120, 120, 140)
        draw.line([(x_at(i), 170), (x_at(i), 170 - h)],
                  fill=colour)
    draw.text((left, 178), "VAD per frame",
              fill=(180, 180, 195))
    for seg in compiled["segments"]:
        x0, x1 = x_at(seg["start_frame"]), \
            x_at(seg["end_frame"])
        draw.rectangle([x0, 205, max(x1, x0 + 2), 235],
                       fill=(70, 140, 220))
    draw.text((left, 242), "speech segments (lag-corrected)",
              fill=(180, 180, 195))
    for run in compiled["phone_runs"]:
        x0, x1 = x_at(run["start_frame"]), \
            x_at(run["end_frame"])
        colour = (220, 90, 90) if run["phone"] == "?" \
            else (240, 190, 90)
        draw.rectangle([x0, 268, max(x1, x0 + 2), 298],
                       outline=colour)
        if x1 - x0 >= 14:
            draw.text((x0 + 2, 276), run["phone"],
                      fill=colour)
    draw.text((left, 306),
              "phone runs (? = uncertain, never guessed)",
              fill=(180, 180, 195))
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
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    facts = {k: rendered.get(k) for k in (
        "frame_count", "speech_share", "segment_count",
        "uncertain_share", "mean_top_prob", "lag_ms",
        "sha256")}
    if not str(film.get("name", "") or "").strip():
        add("phonepost-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("phonepost-source-undeclared", "error",
            "featurizer source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("phonepost-licence-unknown", "error",
            "featurizer licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the featurizer",
            "declared")
        complete = False
    if source.get("claims_transcript"):
        add("phonepost-transcript-claim", "error",
            "phone posteriors are claimed as a transcript; "
            "this featurizer is a timing pre-aligner only",
            "transcribe with a real ASR/aligner gate",
            "honesty")
        complete = False
    frames_in = d.get("frames") if isinstance(d, dict) \
        else None
    if isinstance(frames_in, (list, tuple)) \
            and len(frames_in) < PHONEPOST_MIN_FRAMES:
        add("phonepost-too-few-frames", "error",
            "only %d frame(s); a timing track needs at "
            "least %d" % (len(frames_in),
                          PHONEPOST_MIN_FRAMES),
            "featurize a real audio span", "frames")
        complete = False
    try:
        proof = phonepost_compile(
            frames_in,
            frame_ms=d.get("frame_ms", 20.0),
            lag_ms=d.get("lag_ms", 0.0),
            source=source)
    except (ValueError, TypeError, ImportError) as exc:
        proof = None
        add("phonepost-invalid-input", "error", str(exc),
            "fix the frames inside the phone-posterior "
            "contract", "frames")
        complete = False
    if proof is not None:
        if rendered.get("sha256") != proof["sha256"]:
            add("phonepost-rendered-mismatch", "error",
                "shipped timing track is not the "
                "re-derived phone-posterior compile",
                "ship phonepost_compile(...) verbatim",
                "output")
            complete = False
        elif any(rendered.get(key) != proof[key]
                 for key in ("frame_count", "speech_share",
                             "segment_count",
                             "uncertain_share",
                             "mean_top_prob", "segments",
                             "phone_runs")):
            add("phonepost-measured-mismatch", "error",
                "shipped timing facts differ from the "
                "re-derived measurements",
                "ship the measured facts verbatim",
                "output")
            complete = False
        if proof["segment_count"] == 0:
            add("phonepost-no-speech", "error",
                "no speech segment survived VAD hysteresis",
                "the audio has no detectable speech; do "
                "not time captions from silence",
                "segments")
            complete = False
        if proof["speech_share"] < 0.02 \
                or proof["speech_share"] > 0.98:
            add("phonepost-speech-share-extreme", "error",
                "speech share %.0f%% is degenerate"
                % (100 * proof["speech_share"],),
                "check the VAD track against the audio",
                "segments")
            complete = False
        elif proof["speech_share"] > 0.90:
            add("phonepost-speech-share-high", "warning",
                "speech share %.0f%%; pauses are barely "
                "visible to this VAD"
                % (100 * proof["speech_share"],),
                "confirm the track is not music/noise",
                "segments")
        if proof["uncertain_share"] \
                > PHONEPOST_UNCERTAIN_MAX:
            add("phonepost-uncertain-high", "error",
                "%.0f%% of speech frames have no confident "
                "phone (max %.0f%%)"
                % (100 * proof["uncertain_share"],
                   100 * PHONEPOST_UNCERTAIN_MAX),
                "posteriors too weak to time from; use a "
                "real aligner", "phones")
            complete = False
        elif proof["uncertain_share"] \
                > PHONEPOST_UNCERTAIN_WARN:
            add("phonepost-uncertain-many", "warning",
                "%.0f%% of speech frames are uncertain"
                % (100 * proof["uncertain_share"],),
                "listen before trusting phone boundaries",
                "phones")
        if proof["lag_ms"] > PHONEPOST_LAG_WARN_MS:
            add("phonepost-lag-large", "warning",
                "declared output lag %.0f ms is large; "
                "boundaries were shifted back by it"
                % proof["lag_ms"],
                "confirm the lag figure for this engine",
                "segments")
        per = source.get("per_percent")
        if per is None:
            add("phonepost-per-undeclared", "warning",
                "phone error rate not declared; accuracy "
                "caveat is missing",
                "declare source.per_percent from the "
                "model card", "honesty")
        elif isinstance(per, (int, float)) \
                and not isinstance(per, bool) \
                and per > PHONEPOST_PER_WARN:
            add("phonepost-per-high", "warning",
                "declared phone error %.1f%% is high; "
                "timing aid only, never text"
                % float(per),
                "keep captions from the approved script",
                "honesty")
        if proof["mean_top_prob"] \
                and proof["mean_top_prob"] < 0.50:
            add("phonepost-weak-posteriors", "warning",
                "mean top phone probability %.2f is weak"
                % proof["mean_top_prob"],
                "treat phone runs as rough boundaries",
                "phones")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in PHONEPOST_STATUSES:
            add("phonepost-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("phonepost-output-failed", "error",
                "the phone-posterior job failed",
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
                "code": "phonepost-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "phonepost-accept-unknown-code",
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
        raise ValueError("phonepost bundle must be a dict")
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
            "frames": d.get("frames"),
            "frame_ms": d.get("frame_ms", 20.0),
            "lag_ms": d.get("lag_ms", 0.0),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def phonepost_plan(d):
    """خطّط بوابة توقيت احتمالات الفونيمات/VAD (نموذج
    wakephonehubert — نموذج فقط). ``d`` هي {"film":
    {"name"}, "source": {"engine", "licence",
    "per_percent"}, "frames": [{vad, phones}], "frame_ms",
    "lag_ms", "rendered": <مخرج phonepost_compile>,
    "status", "accepted": [...]}. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا (المقاطع والجريانات وعدم
    اليقين والهاش معاد اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "phonepost", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "phonepost_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "phonepost_verified": verified,
        "facts": facts})
    return normalised


def phonepost_check(plan):
    """تحقق من قاموس :func:`phonepost_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "phonepost":
        raise ValueError("not a phonepost_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "phonepost_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "phonepost_verified": verified,
            "facts": facts,
            "coverage": phonepost_coverage()}


def phonepost_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = phonepost_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = phonepost_text(plan)
    return result


def phonepost_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = phonepost_check(plan)
    lines = ["phonepost: %d error(s), %d warning(s), "
             "phonepost_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["phonepost_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def phonepost_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    phonepost_compile تقطع الكلام بتباطؤ VAD حقًا وتصحح
    التأخر المعلن وتطوي جريانات الفونيم الأعلى وتعلّم
    الضعيف غير مؤكد؛ صدق الاحتمالات نفسها عمل المستخرج
    محكومًا بمعدل خطئه المعلن — هذه البوابة لا تحوّل
    الفونيمات إلى نص أبدًا."""
    pipeline = [
        ("declared", "covered",
         "film, featurizer, licence, lag/PER declared"),
        ("frames", "covered",
         "posterior mass <= 1, budgets refuse"),
        ("segments", "covered",
         "VAD hysteresis, lag corrected"),
        ("phones", "covered",
         "argmax runs in speech, weak frames uncertain"),
        ("honesty", "covered",
         "uncertainty/PER measured, transcript claim "
         "refused"),
        ("output", "covered",
         "segments/runs re-derived, sha pinned"),
    ]
    return {"total": len(PHONEPOST_GUARANTEES),
            "enforced": len(PHONEPOST_GUARANTEES),
            "guarantees": [g[0]
                           for g in PHONEPOST_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {frames, frame_ms?, lag_ms?, film,
    source} فيُجمَّع المسار هنا (mode: "measure")؛ بلا
    مخرج وبلا إطارات تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("phonepost needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("frames"):
            raise ValueError(
                "phonepost needs rendered, or frames")
        bundle["rendered"] = phonepost_compile(
            bundle["frames"],
            frame_ms=bundle.get("frame_ms", 20.0),
            lag_ms=bundle.get("lag_ms", 0.0),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = phonepost_report(phonepost_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التوقيت من احتمالات الفونيمات وVAD: "
        "تُجمَّع إطارات {vad, phones} كل 20ms إلى مقاطع "
        "كلام بتباطؤ VAD وجريانات فونيم أرجح داخل الكلام "
        "فقط، مصححة التأخر المعلن، والضعيف «?» غير مؤكد "
        "لا يُخترع، بهاش مثبّت ومعدل خطأ معلن — محاذٍ "
        "زمني أولي لا نص مفرّغ أبدًا؛ بخلاف قطع الكلام "
        "من طاقة الصوت أو تنبؤ التوقيت من النص، هذه "
        "تحكم على قياسات المستخرج لكل إطار",
        "film{name}, source{engine,licence,per_percent}, "
        "frames[{vad,phones}], frame_ms?, lag_ms?, "
        "rendered? | frames, accepted?"),
}
