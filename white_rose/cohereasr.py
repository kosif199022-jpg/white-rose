"""بوابة خلفية ASR بتوقيت كلمات أصلي (film.cohere).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
فكرة بوابة ``cohere`` في القلم الحي: كلمات حرفية
مؤقّتة من نموذج تعرّف كلام بتوقيت كلمات أصلي
تُجمَّع وتُفحص — شبكة توقيت بيئة التشغيل مقيسة
(10ms لـTransformers و80ms لـvLLM، والكلمات خارج
الشبكة مدرجة أبدًا لا تُقرَّب صامتة)، والنص
المنظَّف (clean) يُقارَن بالحرفي (verbatim) بمفاتيح
مطوية: قد يسقط حشوات/تكرارات، لكن كلمات محتوى
مُدخَلة أو مستبدَلة تُظهَر أبدًا لا تُقبل صامتة،
وقاعدة المقطع القصير منفذة (دون 4 ثوانٍ اللغة
تُمرَّر صراحة لا كشفًا تلقائيًا)، وتوافق اللغة
المكشوفة مقيس. فكرة Cohere Transcribe 2.0/Nano
مدروسة منها (Apache-2.0 حسب البطاقة/الوثائق كما
دوّنها القلم) — نموذج فقط، لا أوزان ولا كود
منسوخ، وAPI المدفوع المستضاف مستبعَد.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل —
لا ``film.cohere`` ولا بوابة ASR بتوقيت كلمات
أصلي في النواة): ``film.jais`` يجمّع مقاطع عربية
بلهجة/تشكيل/لاكلام، و``film.ctc`` يفكّ تيار رموز
CTC، و``film.darija`` يوجّه كلمات مؤقّتة لكل
لغة، و``film.word_caption`` يجمّع توقيتات كلمات
إلى VTT. هذه وحدها تحكم على نتيجة ASR بتوقيت
كلمات أصلي بوضعيها الحرفي والمنظَّف وشبكة
بيئتها وقاعدة مقطعها القصير.

- :func:`cohere_asr_compile` تجميع الكلمات
  الحرفية إلى نص مفرّغ مفحوص وحقائقه المقيسة
  (فرق التنظيف، انحراف الشبكة، توافق اللغة،
  VTT حرفي) وهاش الإثبات.
- :func:`cohere_png_bytes` ورقة خلفية PNG (خط
  زمني للكلمات).
- البوابة ``cohere_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, words, mode,
  language, detected_language, detect_confidence,
  duration_s, runtime, clean_text, rendered,
  status, accepted} بست ضمانات: إعلان، وضع، لغة،
  شبكة، توقيت، ومخرج معاد اشتقاقه بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛
  التحذير وحده يسحب ``cohere_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

حد صريح: أن النموذج سمع الكلمات صوابًا يبقى
محصورًا بـWER المعلن وحكم الأذن؛ البوابة لا
تسمع الصوت. اختلاف موثّق خارج الإثبات: رفض
NaN/Inf أشدّ في مدخلات التجميع (ثقة الكشف/
المدة/أزمنة الكلمات/الاحتمالات عبر فحص منتهٍ).
"""

import difflib
import hashlib
import io
import json
import math

from .foldkey import arabic_fold_key
from .word_caption import word_caption_compile

CAPABILITY = "film.cohere"

COHERE_GUARANTEES = (
    ("declared", "film, ASR source, licence and WER declared"),
    ("mode", "verbatim/clean mode declared; clean diff "
     "measured, content insertions surfaced"),
    ("language", "explicit language under 4 s; detected "
     "language agreement measured"),
    ("grid", "word times measured against the runtime "
     "timestamp grid, never snapped"),
    ("timing", "words ordered, inside the audio, gaps and "
     "speech rate measured"),
    ("output", "transcript + VTT re-derived, sha pinned, done"),
)
COHERE_STATUSES = ("completed", "failed")
COHERE_MODES = ("verbatim", "clean")
COHERE_RUNTIMES = {"transformers": 0.010, "vllm": 0.080}
COHERE_MIN_WORDS = 3
COHERE_MAX_WORDS = 5000
COHERE_SHORT_CLIP_S = 4.0
COHERE_WER_MAX = 30.0
COHERE_WER_WARN = 20.0
COHERE_OFFGRID_MAX = 0.25
COHERE_OFFGRID_WARN = 0.05
COHERE_DELETE_MAX = 0.35
COHERE_DELETE_WARN = 0.15
COHERE_DETECT_CONF_WARN = 0.60
COHERE_FILLERS = frozenset((
    "يعني", "اه", "آه", "امم", "همم", "ايه", "uh", "um",
    "er", "erm", "hmm"))

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")


def _licence_ok(value):
    text = str(value or "").strip().lower()
    return bool(text) and any(
        text == ok or text.startswith(ok + " ")
        or text.startswith(ok + "(")
        for ok in _OK_LICENCES)


def _number(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool) \
        and math.isfinite(float(value))


def cohere_asr_compile(words, mode="verbatim", language="ar",
                       detected_language=None,
                       detect_confidence=None,
                       duration_s=None,
                       runtime="transformers",
                       clean_text=None, source=None):
    """جمّع مخرج ASR بتوقيت كلمات أصلي، مفحوصًا.

    ``words`` قائمة [{word, start_s, end_s, prob?}]
    بالصورة الحرفية. ``mode`` هي verbatim|clean؛
    وفي وضع clean يكون ``clean_text`` نص النموذج
    المنظَّف ويُقارَن كلمةً كلمة (مفاتيح مطوية)
    بالكلمات الحرفية: الحذف والإدخال والاستبدال
    مدرجة. ``language`` رمز صريح أو "auto"؛
    و``detected_language``/``detect_confidence``
    يحملان نتيجة الكشف التلقائي. أزمنة الكلمات
    مقيسة على شبكة البيئة (transformers ‏10ms،
    vllm ‏80ms)؛ الحدود خارج الشبكة معدودة بأقصى
    انحراف، أبدًا لا تُقرَّب. الميزانيات ترفض؛
    الأشكال السيئة ترفع ValueError."""
    if not isinstance(words, (list, tuple)) or not words:
        raise ValueError("words must be a non-empty list")
    if len(words) > COHERE_MAX_WORDS:
        raise ValueError("words %d over the %d budget"
                         % (len(words), COHERE_MAX_WORDS))
    mode = str(mode or "").strip().lower()
    if mode not in COHERE_MODES:
        raise ValueError("mode %r not in %s"
                         % (mode, "/".join(COHERE_MODES)))
    runtime = str(runtime or "").strip().lower()
    if runtime not in COHERE_RUNTIMES:
        raise ValueError("runtime %r not in %s"
                         % (runtime,
                            "/".join(COHERE_RUNTIMES)))
    grid = COHERE_RUNTIMES[runtime]
    language = str(language or "").strip().lower()
    if not language or (language != "auto"
                        and not (2 <= len(language) <= 3
                                 and language.isalpha())):
        raise ValueError("language %r is not a code or auto"
                         % (language,))
    if detected_language is not None:
        detected_language = str(
            detected_language).strip().lower()
        if not (2 <= len(detected_language) <= 3
                and detected_language.isalpha()):
            raise ValueError("detected_language %r is not "
                             "a code" % (detected_language,))
    if detect_confidence is not None:
        if not _number(detect_confidence) \
                or not 0.0 <= float(detect_confidence) <= 1.0:
            raise ValueError(
                "detect_confidence outside 0..1")
        detect_confidence = round(float(detect_confidence), 6)
    if duration_s is not None:
        if not _number(duration_s) \
                or float(duration_s) <= 0:
            raise ValueError("duration_s must be positive")
        duration_s = float(duration_s)
    if mode == "clean" and not (
            isinstance(clean_text, str)
            and clean_text.strip()):
        raise ValueError("clean mode needs clean_text")
    if clean_text is not None and not isinstance(
            clean_text, str):
        raise ValueError("clean_text must be text")
    clean_words, prev_end = [], 0.0
    off_grid, max_dev = 0, 0.0
    gaps, probs = [], []
    for i, w in enumerate(words):
        if not isinstance(w, dict) \
                or not isinstance(w.get("word"), str) \
                or not w["word"].strip():
            raise ValueError("word %d needs text" % i)
        start, end = w.get("start_s"), w.get("end_s")
        for name, value in (("start_s", start),
                            ("end_s", end)):
            if not _number(value) or float(value) < 0:
                raise ValueError(
                    "word %d %s must be >= 0" % (i, name))
        start, end = float(start), float(end)
        if end <= start:
            raise ValueError("word %d end <= start" % i)
        if start < prev_end - 1e-9:
            raise ValueError(
                "word %d overlaps or is out of order" % i)
        if duration_s is not None \
                and end > duration_s + 1e-9:
            raise ValueError("word %d ends past the audio" % i)
        if clean_words:
            gaps.append(round(start - prev_end, 6))
        prev_end = end
        prob = w.get("prob")
        if prob is not None:
            if not _number(prob) \
                    or not 0.0 <= float(prob) <= 1.0:
                raise ValueError(
                    "word %d prob outside 0..1" % i)
            probs.append(float(prob))
        dev = 0.0
        for t in (start, end):
            dev = max(dev, abs(t / grid - round(t / grid))
                      * grid)
        max_dev = max(max_dev, dev)
        word_off = dev > 0.001
        off_grid += 1 if word_off else 0
        clean_words.append({
            "word": w["word"], "start_s": round(start, 6),
            "end_s": round(end, 6),
            "prob": (round(float(prob), 6)
                     if prob is not None else None),
            "off_grid": word_off,
            "grid_deviation_ms": round(dev * 1000.0, 3)})
    verbatim_text = " ".join(w["word"] for w in clean_words)
    folded = [arabic_fold_key(w["word"]) for w in clean_words]
    repeats = sum(1 for a, b in zip(folded, folded[1:])
                  if a and a == b)
    fillers = [w["word"] for w, key in zip(clean_words, folded)
               if key in COHERE_FILLERS]
    deleted, inserted, replaced = [], [], []
    clean_word_count = None
    if clean_text is not None:
        clean_tokens = clean_text.split()
        clean_word_count = len(clean_tokens)
        clean_folded = [arabic_fold_key(t)
                        for t in clean_tokens]
        matcher = difflib.SequenceMatcher(
            a=folded, b=clean_folded, autojunk=False)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "delete":
                deleted.extend(w["word"]
                               for w in clean_words[i1:i2])
            elif tag == "insert":
                inserted.extend(clean_tokens[j1:j2])
            elif tag == "replace":
                replaced.append({
                    "verbatim": [w["word"] for w in
                                 clean_words[i1:i2]],
                    "clean": clean_tokens[j1:j2]})
    span_s = round(prev_end, 6)
    effective_duration = duration_s if duration_s is not None \
        else span_s
    caption = word_caption_compile(
        [(w["word"], w["start_s"], w["end_s"])
         for w in clean_words])
    out = {
        "status": "completed",
        "mode": mode, "language": language,
        "detected_language": detected_language,
        "detect_confidence": detect_confidence,
        "language_agrees": (
            None if detected_language is None
            or language == "auto"
            else detected_language == language),
        "runtime": runtime, "grid_ms": round(grid * 1000.0, 3),
        "duration_s": duration_s, "span_s": span_s,
        "short_clip": effective_duration < COHERE_SHORT_CLIP_S,
        "short_clip_auto": bool(
            effective_duration < COHERE_SHORT_CLIP_S
            and language == "auto"),
        "words": clean_words, "word_count": len(clean_words),
        "verbatim_text": verbatim_text,
        "clean_text": clean_text,
        "clean_word_count": clean_word_count,
        "deleted_words": deleted,
        "inserted_words": inserted,
        "replaced": replaced,
        "deletion_share": round(
            len(deleted) / len(clean_words), 6),
        "non_filler_deleted": [
            w for w in deleted
            if arabic_fold_key(w) not in COHERE_FILLERS],
        "filler_words": fillers,
        "repeat_count": repeats,
        "off_grid_words": off_grid,
        "off_grid_share": round(
            off_grid / len(clean_words), 6),
        "max_grid_deviation_ms": round(max_dev * 1000.0, 3),
        "max_gap_s": max(gaps, default=0.0),
        "words_per_second": round(
            len(clean_words) / span_s, 6) if span_s else 0.0,
        "mean_word_prob": round(sum(probs) / len(probs), 6)
        if probs else None,
        "vtt": caption["vtt"],
        "vtt_verbatim": caption["verbatim"],
        "cue_count": caption["cue_count"],
        "source": source,
    }
    canonical = json.dumps(out, ensure_ascii=False,
                           sort_keys=True)
    out["sha256"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    return out


def cohere_png_bytes(words, **kwargs):
    """ورقة خلفية: خط زمني للكلمات الحرفية، خارج
    الشبكة حمراء والحشوات كهرمانية، مع حقائق
    الوضع/اللغة/الشبكة."""
    from PIL import Image, ImageDraw
    compiled = cohere_asr_compile(words, **kwargs)
    width, height = 960, 420
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((40, 12),
              "cohere asr: mode %s, language %s (detected %s), "
              "grid %.0fms, %d word(s)"
              % (compiled["mode"], compiled["language"],
                 compiled["detected_language"] or "-",
                 compiled["grid_ms"], compiled["word_count"]),
              fill=(235, 235, 240))
    span = max(compiled["span_s"], 0.001)
    y = 70
    for w in compiled["words"][:24]:
        x0 = 40 + (width - 80) * w["start_s"] / span
        x1 = 40 + (width - 80) * w["end_s"] / span
        colour = (220, 90, 90) if w["off_grid"] else \
            (230, 180, 80) if arabic_fold_key(w["word"]) \
            in COHERE_FILLERS else (90, 200, 140)
        draw.rectangle([x0, y, max(x0 + 3, x1), y + 26],
                       fill=colour)
    draw.text((40, y + 44),
              "off-grid %d (%.0f%%, max dev %.1fms), fillers "
              "%d, repeats %d"
              % (compiled["off_grid_words"],
                 100 * compiled["off_grid_share"],
                 compiled["max_grid_deviation_ms"],
                 len(compiled["filler_words"]),
                 compiled["repeat_count"]),
              fill=(180, 180, 195))
    draw.text((40, y + 72),
              "clean diff: deleted %d, inserted %d, "
              "replaced %d"
              % (len(compiled["deleted_words"]),
                 len(compiled["inserted_words"]),
                 len(compiled["replaced"])),
              fill=(180, 180, 195))
    draw.text((40, height - 44),
              "short clip %s, short+auto %s, %.2f words/s"
              % (compiled["short_clip"],
                 compiled["short_clip_auto"],
                 compiled["words_per_second"]),
              fill=(235, 235, 240))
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
        "mode", "language", "word_count", "off_grid_share",
        "deletion_share", "sha256")}
    if not str(film.get("name", "") or "").strip():
        add("cohere-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("cohere-source-undeclared", "error",
            "ASR source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("cohere-licence-unknown", "error",
            "ASR licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the ASR model",
            "declared")
        complete = False
    wer = source.get("wer_percent")
    if wer is None:
        add("cohere-wer-undeclared", "warning",
            "word error rate not declared; accuracy caveat "
            "is missing",
            "declare source.wer_percent from the benchmark",
            "declared")
    elif _number(wer):
        if float(wer) > COHERE_WER_MAX:
            add("cohere-wer-high", "error",
                "declared WER %.1f%% over the %.0f%% ceiling"
                % (float(wer), COHERE_WER_MAX),
                "this model mishears too much to caption from",
                "declared")
            complete = False
        elif float(wer) > COHERE_WER_WARN:
            add("cohere-wer-elevated", "warning",
                "declared WER %.1f%% is elevated"
                % float(wer),
                "check the transcript against the audio",
                "declared")
    try:
        proof = cohere_asr_compile(
            d.get("words"), mode=d.get("mode", "verbatim"),
            language=d.get("language", "ar"),
            detected_language=d.get("detected_language"),
            detect_confidence=d.get("detect_confidence"),
            duration_s=d.get("duration_s"),
            runtime=d.get("runtime", "transformers"),
            clean_text=d.get("clean_text"), source=source)
    except (ValueError, TypeError, ImportError) as exc:
        proof = None
        add("cohere-invalid-input", "error", str(exc),
            "fix the words inside the backend contract",
            "timing")
        complete = False
    if proof is not None:
        if proof["word_count"] < COHERE_MIN_WORDS:
            add("cohere-too-few-words", "error",
                "only %d word(s); need at least %d"
                % (proof["word_count"], COHERE_MIN_WORDS),
                "transcribe a real line, not a fragment",
                "timing")
            complete = False
        if rendered.get("sha256") != proof["sha256"]:
            add("cohere-rendered-mismatch", "error",
                "shipped transcript is not the re-derived "
                "cohere_asr_compile output",
                "ship cohere_asr_compile(...) verbatim",
                "output")
            complete = False
        elif any(rendered.get(key) != proof[key]
                 for key in ("verbatim_text", "word_count",
                             "off_grid_share",
                             "deletion_share")):
            add("cohere-measured-mismatch", "error",
                "shipped transcript facts differ from the "
                "re-derived measurements",
                "ship the measured facts verbatim", "output")
            complete = False
        if proof["short_clip_auto"]:
            add("cohere-short-clip-auto", "error",
                "clip under %.0fs transcribed with language "
                "auto; detection is unreliable that short"
                % COHERE_SHORT_CLIP_S,
                "pass the language explicitly (e.g. ar) "
                "under 4s", "language")
            complete = False
        if proof["language_agrees"] is False:
            add("cohere-language-mismatch", "error",
                "detected language %s != declared %s"
                % (proof["detected_language"],
                   proof["language"]),
                "the audio is not the declared language; "
                "re-declare or re-record", "language")
            complete = False
        if proof["language"] == "auto" \
                and proof["detected_language"] is None:
            add("cohere-detected-undeclared", "warning",
                "language auto but no detected language "
                "recorded",
                "record detected_language + confidence",
                "language")
        elif proof["detect_confidence"] is not None \
                and proof["detect_confidence"] \
                < COHERE_DETECT_CONF_WARN:
            add("cohere-detect-weak", "warning",
                "language detection confidence %.2f is weak"
                % proof["detect_confidence"],
                "pass the language explicitly", "language")
        if proof["inserted_words"] or proof["replaced"]:
            add("cohere-clean-invents", "error",
                "clean text inserts %d word(s) and replaces "
                "%d span(s) the verbatim words never said"
                % (len(proof["inserted_words"]),
                   len(proof["replaced"])),
                "clean mode may drop fillers, never invent "
                "content", "mode")
            complete = False
        if proof["deletion_share"] > COHERE_DELETE_MAX:
            add("cohere-clean-deletes-heavy", "error",
                "clean text deletes %.0f%% of verbatim words "
                "(max %.0f%%)"
                % (100 * proof["deletion_share"],
                   100 * COHERE_DELETE_MAX),
                "that is a rewrite, not a cleanup", "mode")
            complete = False
        elif proof["deletion_share"] > COHERE_DELETE_WARN:
            add("cohere-clean-deletes-many", "warning",
                "clean text deletes %.0f%% of verbatim words"
                % (100 * proof["deletion_share"],),
                "check the deleted words by ear", "mode")
        if proof["non_filler_deleted"]:
            add("cohere-clean-deletes-content", "warning",
                "clean text deletes non-filler word(s): %s"
                % ", ".join(proof["non_filler_deleted"][:6]),
                "only fillers/repeats should vanish", "mode")
        if proof["mode"] == "verbatim" \
                and proof["clean_text"] is not None:
            add("cohere-verbatim-with-clean", "warning",
                "verbatim mode shipped with a clean text "
                "attached",
                "ship one mode; verbatim captions must not "
                "drift to clean", "mode")
        if proof["off_grid_share"] > COHERE_OFFGRID_MAX:
            add("cohere-offgrid-heavy", "error",
                "%.0f%% of word boundaries are off the "
                "%.0fms runtime grid (max %.0f%%)"
                % (100 * proof["off_grid_share"],
                   proof["grid_ms"],
                   100 * COHERE_OFFGRID_MAX),
                "these times did not come from the declared "
                "runtime; re-declare or re-align", "grid")
            complete = False
        elif proof["off_grid_share"] > COHERE_OFFGRID_WARN:
            add("cohere-offgrid-some", "warning",
                "%.0f%% of word boundaries are off the "
                "%.0fms grid (max dev %.1fms)"
                % (100 * proof["off_grid_share"],
                   proof["grid_ms"],
                   proof["max_grid_deviation_ms"]),
                "spot-check the off-grid words", "grid")
        if not proof["vtt_verbatim"]:
            add("cohere-vtt-not-verbatim", "error",
                "word-timed VTT does not re-parse verbatim",
                "fix the caption compile before shipping",
                "output")
            complete = False
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in COHERE_STATUSES:
            add("cohere-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("cohere-output-failed", "error",
                "the ASR job failed",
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
                "code": "cohere-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "cohere-accept-unknown-code",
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
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("cohere bundle must be a dict")
    film = d.get("film") if isinstance(
        d.get("film"), dict) else {}
    rendered = dict(d.get("rendered") or {})
    accepted = []
    for a in d.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": d.get("source"),
            "words": d.get("words"),
            "mode": d.get("mode", "verbatim"),
            "language": d.get("language", "ar"),
            "detected_language": d.get("detected_language"),
            "detect_confidence": d.get("detect_confidence"),
            "duration_s": d.get("duration_s"),
            "runtime": d.get("runtime", "transformers"),
            "clean_text": d.get("clean_text"),
            "rendered": rendered,
            "status": d.get("status", rendered.get("status")),
            "accepted": accepted}


def cohere_plan(d):
    """خطّط بوابة خلفية ASR بتوقيت كلمات (نموذج
    Cohere — نموذج فقط). ``d`` هي {"film": {"name"},
    "source": {"engine", "licence", "wer_percent"},
    "words": [...], "mode", "language",
    "detected_language", "detect_confidence",
    "duration_s", "runtime", "clean_text",
    "rendered": <مخرج cohere_asr_compile>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا (الفرق والشبكة والهاش معاد
    اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "cohere", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "cohere_ready": errors == 0 and complete and verified,
        "complete": complete,
        "cohere_verified": verified,
        "facts": facts})
    return normalised


def cohere_check(plan):
    """تحقق من قاموس :func:`cohere_plan`؛ النتائج
    معاد اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "cohere":
        raise ValueError("not a cohere_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "cohere_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "cohere_verified": verified,
            "facts": facts,
            "coverage": cohere_coverage()}


def cohere_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = cohere_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = cohere_text(plan)
    return result


def cohere_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = cohere_check(plan)
    lines = ["cohere: %d error(s), %d warning(s), "
             "cohere_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["cohere_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def cohere_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج
    صريحة: cohere_asr_compile يقارن المنظَّف
    بالحرفي حقًا ويقيس انحراف الشبكة وتوافق
    اللغة؛ أن النموذج سمع الكلمات صوابًا يبقى
    محصورًا بـWER المعلن وحكم الأذن."""
    pipeline = [
        ("declared", "covered",
         "film, engine, licence, WER declared"),
        ("mode", "covered",
         "clean diff measured, inventions surfaced"),
        ("language", "covered",
         "explicit under 4s, agreement measured"),
        ("grid", "covered",
         "runtime grid deviation measured"),
        ("timing", "covered",
         "ordered, in-audio, gaps measured"),
        ("output", "covered", "transcript + VTT "
         "re-derived, sha pinned"),
    ]
    return {"total": len(COHERE_GUARANTEES),
            "enforced": len(COHERE_GUARANTEES),
            "guarantees": [g[0] for g in COHERE_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {film, source, words, ...}
    فيُجمَّع هنا (mode: "measure")؛ بلا مخرج وبلا
    كلمات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("cohere needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("words"):
            raise ValueError(
                "cohere needs rendered, or words")
        bundle["rendered"] = cohere_asr_compile(
            bundle["words"],
            mode=bundle.get("mode", "verbatim"),
            language=bundle.get("language", "ar"),
            detected_language=bundle.get("detected_language"),
            detect_confidence=bundle.get("detect_confidence"),
            duration_s=bundle.get("duration_s"),
            runtime=bundle.get("runtime", "transformers"),
            clean_text=bundle.get("clean_text"),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = cohere_report(cohere_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة خلفية ASR بتوقيت كلمات أصلي: كلمات "
        "حرفية مؤقّتة تُجمَّع وتُفحص بشبكة بيئة "
        "مقيسة (10ms/80ms، خارج الشبكة مدرج أبدًا "
        "لا يُقرَّب) وفرق نص منظَّف بمفاتيح مطوية "
        "يسقط الحشوات فقط والإدخال/الاستبدال "
        "يُظهَران، ولغة صريحة تحت 4 ثوانٍ وتوافق "
        "لغة مكشوفة مقيس — بخلاف محوّل المقاطع، "
        "هذه تحكم على نتيجة توقيت الكلمات الأصلي "
        "نفسها",
        "film{name}, source{engine,licence,"
        "wer_percent}, words[], mode?, language?, "
        "detected_language?, detect_confidence?, "
        "duration_s?, runtime?, clean_text?, "
        "rendered? | words, accepted?"),
}
