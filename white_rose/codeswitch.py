"""بوابة نطاقات تبديل اللغة (film.codeswitch).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``codeswitch`` في القلم الحي (هبطت على main بعد ``ae327b6``
حتى ``ed9172c``): سطر دعاء/أغنية مختلط عربي/إنجليزي يبدّل
اللغة في منتصفه، وعلى مواضع التبديل يتوقف المسار المنطوق
وترتيب الترجمة ثنائي الاتجاه وتوازن «العربية أولًا». هنا
تقطيع وتوقيت من الصفر: رموز الكلمات تُصنَّف عربية/لاتينية/
أرقامًا، وعلامات الترقيم والمسافات تلتصق بنطاق مجاور (لا
نطاق لها وحدها إلا إن كان النص كله كذلك)، والمتجاورات من
الصنف نفسه تندمج، فيبلّط مجموع نصوص النطاقات المدخل
حرفيًا وتبلّط الإزاحات [0, len(text)) تمامًا. كل نطاق
موسوم لغة (ar-EG/ar، en، num) وموقّت: العربية بمحوّل
``phoneme_timing`` المحلي باللهجة المعلنة (غير المشكولة
تُقاس لكن تُعلَّم)، واللاتينية بنموذج مقاطع حتمي صغير
(مجموعات حروف متحركة، 0.22ث للمقطع)، والأرقام بتقدير
0.32ث للرقم — الكل مقسوم على ``rate``. نقاط التبديل
والحصص وهاش sha256 مثبّت تأتي معها. الفكرة والعتبات
مدروسة من مرجع القلم؛ الكود هنا من الصفر بمكتبة قياسية
فقط، بلا استيراد من القلم وبلا نسخ حرفي وبلا أي مسار
مدفوع، وفكرة نموذج tiny-voca-neural-egyptian المدروسة
عند القلم نموذج فقط بلا كود أو أوزان منسوخة.

الفرق عن القدرات القريبة: ``film.phoneme_timing`` توقّت
العربية وحدها، و``film.word_caption``/``film.caption_qa``
تجمع/تدقق ملفات الترجمة، و``language_layers`` طبقات إنتاج
لغوية. هذه تضيف عقد التبديل نفسه: أين يبدّل السطر لغته،
وكم مرة، وبأي توازن، قبل أن يغنّيه صوت أو يعرضه سطر.

- :func:`codeswitch_spans` التقطيع نفسه: نطاقات + نقاط
  تبديل + مجاميع (مدة، عدد تبديلات، حصتا العربية
  واللاتينية، نسبة التشكيل، أرقام) + ``sha256``.
- البوابة ``codeswitch_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, text, dialect, rate,
  measured, status, accepted} بست ضمانات: إعلان، حرفية
  التبليط والإزاحات، توقيت معاد اشتقاقه، كثافة تبديل
  قابلة للغناء/القراءة، توازن عربي أول وتشكيل مرئي،
  ومخرج معاد اشتقاقه بهاش مثبّت. الإعفاءات ``accepted``
  بكود دقيق + سبب مكتوب؛ التحذير وحده يسحب
  ``codeswitch_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: غناء التبديل نفسه يبقى عند محرك الصوت، ولا يحل
محل صوت الدعاء المرجعي؛ وتوقيت اللاتينية/الأرقام تقدير
حتمي معلن لا قياس صوتي، والأرقام تُعلَّم دائمًا لأن
صورتها المنطوقة تحتاج تأكيدًا بشريًا.
"""

import hashlib
import json

from .phoneme_timing import (PHONEME_DIALECTS,
                             PHONEME_VOCAL_MIN,
                             arabic_phoneme_timing)

CAPABILITY = "film.codeswitch"

CODESWITCH_GUARANTEES = (
    ("declared", "الفيلم والمصدر والنص واللهجة معلنة"),
    ("verbatim", "نصوص النطاقات تبلّط المدخل حرفيًا"),
    ("timing", "مدد النطاقات معاد اشتقاقها لكل لغة"),
    ("density", "عدد التبديلات وكثافتها قابلة للغناء"),
    ("balance", "حصة عربية أولى والتشكيل مرئي"),
    ("output", "النطاقات معاد اشتقاقها والهاش مثبّت"),
)
CODESWITCH_STATUSES = ("completed", "failed")
CODESWITCH_SWITCH_WARN = 4
CODESWITCH_SWITCH_MAX = 6
CODESWITCH_LATIN_WARN = 0.35
CODESWITCH_LATIN_MAX = 0.60
CODESWITCH_VOCAL_WARN = PHONEME_VOCAL_MIN
CODESWITCH_EN_SYLLABLE_S = 0.22
CODESWITCH_DIGIT_S = 0.32
CODESWITCH_DIALECTS = dict(PHONEME_DIALECTS)

_CONNECTORS = "'’-."

# نطاقات Unicode العربية (أساسية + ملحقة + عرضية).
_ARABIC_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F),
                  (0x08A0, 0x08FF), (0xFB50, 0xFDFF),
                  (0xFE70, 0xFEFF))


def _char_class(ch):
    """صنّف حرفًا: digits / arabic / latin / other."""
    code = ord(ch)
    if ch.isdigit() or 0x0660 <= code <= 0x0669 \
            or 0x06F0 <= code <= 0x06F9:
        return "digits"
    if any(lo <= code <= hi for lo, hi in _ARABIC_RANGES):
        return "arabic"
    if "a" <= ch <= "z" or "A" <= ch <= "Z" \
            or (0x00C0 <= code <= 0x024F
                and ch not in "×÷"):
        return "latin"
    return "other"


def _syllables(word):
    """مقاطع كلمة لاتينية بمجموعات الحروف المتحركة.

    ``y`` بعد ساكن تتحرك، و``e`` أخيرة صامتة تسقط ما لم
    تكن بعد ``l`` ساكنة قبلها (love/shine مقابل table)."""
    letters = [c for c in word.lower() if "a" <= c <= "z"]
    if not letters:
        return 0
    groups = 0
    prev_vowel = False
    for i, c in enumerate(letters):
        vowel = c in "aeiou" or (
            c == "y" and i > 0
            and letters[i - 1] not in "aeiouy")
        if vowel and not prev_vowel:
            groups += 1
        prev_vowel = vowel
    if letters[-1] == "e" and groups > 1 \
            and letters[-2] not in "aeiou" \
            and not (letters[-2] == "l"
                     and len(letters) > 2
                     and letters[-3] not in "aeiou"):
        groups -= 1
    return max(groups, 1)


def _word_count(span_text, kind):
    """عدّ كلمات صنف داخل نطاق؛ الوصلات الداخلية
    (don't / well-known / 3.14) لا تكسر الكلمة."""
    count = 0
    in_word = False
    for i, ch in enumerate(span_text):
        if _char_class(ch) == kind:
            if not in_word:
                count += 1
            in_word = True
        elif ch in _CONNECTORS and in_word \
                and i + 1 < len(span_text) \
                and _char_class(span_text[i + 1]) == kind:
            pass
        else:
            in_word = False
    return count


def _raw_spans(text):
    """نطاقات [kind, start, end] تبلّط النص تمامًا.

    جولات قصوى من الصنف نفسه، ثم الوصلات الداخلية تنطوي
    في كلمتها، ثم «other» يلتصق بالسابق (أو ينتظر التالي
    إن كان في المقدمة)، وأخيرًا يندمج المتجاور المتماثل."""
    runs = []
    for i, ch in enumerate(text):
        kind = _char_class(ch)
        if runs and runs[-1][0] == kind:
            runs[-1][2] = i + 1
        else:
            runs.append([kind, i, i + 1])
    folded = []
    for idx, (kind, start, end) in enumerate(runs):
        seg = text[start:end]
        if kind == "other" and folded \
                and idx + 1 < len(runs) \
                and runs[idx + 1][0] == folded[-1][0] \
                and folded[-1][0] != "other" \
                and all(c in _CONNECTORS for c in seg):
            folded[-1][2] = end
        elif folded and folded[-1][0] == kind \
                and folded[-1][2] == start:
            folded[-1][2] = end
        else:
            folded.append([kind, start, end])
    raw = []
    pending_start = None
    for kind, start, end in folded:
        if kind == "other":
            if raw:
                raw[-1][2] = end
            elif pending_start is None:
                pending_start = start
            continue
        if pending_start is not None:
            start = pending_start
            pending_start = None
        if raw and raw[-1][0] == kind:
            raw[-1][2] = end
        else:
            raw.append([kind, start, end])
    if not raw:
        raw = [["other", 0, len(text)]]
    return raw


def codeswitch_spans(text, dialect="egyptian", rate=1.0):
    """قطّع نصًا مختلطًا عربيًا/إنجليزيًا لنطاقات موقّتة.

    ``dialect`` اسم من ``CODESWITCH_DIALECTS`` (egyptian
    ← ar-EG، msa ← ar) و``rate`` موجب؛ النص الفارغ أو
    اللهجة المجهولة أو المعدل غير الموجب ترفع بدل
    التخمين. يعيد النطاقات ونقاط التبديل والمجاميع
    وهاشًا مثبّتًا؛ مجموع نصوص النطاقات هو ``text``
    حرفيًا دائمًا."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")
    conv = PHONEME_DIALECTS.get(
        str(dialect or "").strip().lower())
    if conv is None:
        raise ValueError("dialect must be msa or egyptian")
    try:
        rate = float(rate)
    except (TypeError, ValueError):
        raise ValueError("rate must be a number > 0")
    if not rate > 0 or rate != rate \
            or rate in (float("inf"),):
        raise ValueError("rate must be > 0")
    lang_of = {"arabic": "ar-EG" if conv == "egyptian"
               else "ar", "latin": "en",
               "digits": "num", "other": "other"}
    spans = []
    letters_total = 0
    vocalised_total = 0
    for kind, start, end in _raw_spans(text):
        seg = text[start:end]
        span = {"text": seg, "start": start, "end": end,
                "kind": kind, "lang": lang_of[kind],
                "word_count": _word_count(seg, kind)
                if kind != "other" else 0}
        if kind == "arabic":
            clean = "".join(
                c if _char_class(c) == "arabic"
                or c in " ،؛؟.!" else " " for c in seg)
            clamped = min(max(rate, 0.5), 2.0)
            timed = arabic_phoneme_timing(
                clean.strip(), rate=clamped, dialect=conv)
            span["duration_s"] = round(
                timed["total_s"] * clamped / rate, 6)
            span["said"] = timed["said"]
            span["vocal_ratio"] = timed["vocal_ratio"]
            span["vocalised"] = timed["vocal_ratio"] \
                >= CODESWITCH_VOCAL_WARN
            span["unvocalised"] = not span["vocalised"]
            span["letters"] = timed["letters"]
            span["vocalised_letters"] = timed["vocalised"]
            letters_total += timed["letters"]
            vocalised_total += timed["vocalised"]
        elif kind == "latin":
            syllables = sum(
                _syllables(w)
                for w in seg.replace("-", " ").split())
            span["syllable_count"] = syllables
            span["duration_s"] = round(
                syllables * CODESWITCH_EN_SYLLABLE_S
                / rate, 6)
        elif kind == "digits":
            digit_count = sum(
                1 for c in seg if _char_class(c) == "digits")
            span["digit_count"] = digit_count
            span["duration_s"] = round(
                digit_count * CODESWITCH_DIGIT_S / rate, 6)
        else:
            pause = 0.35 if any(c in ".!?؟" for c in seg) \
                else 0.18 if any(c in ",،;؛" for c in seg) \
                else 0.0
            span["duration_s"] = round(pause / rate, 6)
        spans.append(span)
    switches = [{
        "offset": cur["start"],
        "from_lang": prev["lang"], "to_lang": cur["lang"],
        "from_kind": prev["kind"], "to_kind": cur["kind"]}
        for prev, cur in zip(spans, spans[1:])
        if prev["lang"] != cur["lang"]]
    words = sum(s["word_count"] for s in spans)
    arabic_words = sum(s["word_count"] for s in spans
                       if s["kind"] == "arabic")
    latin_words = sum(s["word_count"] for s in spans
                      if s["kind"] == "latin")
    digit_count = sum(s.get("digit_count", 0) for s in spans)
    vocal_ratio = round(vocalised_total / letters_total, 6) \
        if letters_total else 0.0
    measured = {
        "status": "completed",
        "text": text,
        "dialect": conv,
        "rate": rate,
        "spans": spans,
        "span_count": len(spans),
        "switch_points": switches,
        "switch_count": len(switches),
        "word_count": words,
        "arabic_words": arabic_words,
        "latin_words": latin_words,
        "digit_count": digit_count,
        "has_digits": digit_count > 0,
        "duration_s": round(sum(
            s["duration_s"] for s in spans), 6),
        "arabic_share": round(arabic_words / words, 6)
        if words else 0.0,
        "latin_share": round(latin_words / words, 6)
        if words else 0.0,
        "vocal_ratio": vocal_ratio,
        "unvocalised_arabic_share": round(
            1.0 - vocal_ratio, 6) if letters_total else 0.0,
    }
    canon = {k: measured[k] for k in (
        "text", "dialect", "rate", "spans",
        "switch_points", "duration_s", "switch_count",
        "arabic_share", "latin_share")}
    measured["sha256"] = hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()
    return measured


def _declared(bundle):
    """استخرج (label, text, dialect, rate) من الحزمة؛
    النص/اللهجة/المعدل قد تركب في قاموس source أيضًا."""
    source = bundle.get("source") \
        if isinstance(bundle, dict) else None
    if isinstance(source, dict):
        label = source.get("label") or source.get("name")
        text = bundle.get("text", source.get("text"))
        dialect = bundle.get("dialect",
                             source.get("dialect"))
        rate = bundle.get("rate", source.get("rate", 1.0))
    else:
        label = source
        text = bundle.get("text") \
            if isinstance(bundle, dict) else None
        dialect = bundle.get("dialect") \
            if isinstance(bundle, dict) else None
        rate = bundle.get("rate", 1.0) \
            if isinstance(bundle, dict) else 1.0
    return label, text, dialect, rate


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
    label, text, dialect, rate = _declared(bundle)
    dialect = str(dialect or "").strip()
    conv = PHONEME_DIALECTS.get(dialect.lower())
    complete = True
    derived = None
    if isinstance(text, str) and text.strip() \
            and conv is not None:
        try:
            derived = codeswitch_spans(
                text, dialect=conv, rate=rate)
        except (ValueError, TypeError):
            derived = None
    facts = {
        "span_count": derived["span_count"] if derived else 0,
        "switch_count": derived["switch_count"]
        if derived else 0,
        "word_count": derived["word_count"] if derived else 0,
        "duration_s": derived["duration_s"]
        if derived else None,
        "arabic_share": derived["arabic_share"]
        if derived else None,
        "latin_share": derived["latin_share"]
        if derived else None,
        "vocal_ratio": derived["vocal_ratio"]
        if derived else None,
        "digit_count": derived["digit_count"]
        if derived else 0,
        "dialect": conv,
        "langs": [s["lang"] for s in derived["spans"]]
        if derived else [],
        "sha256": measured.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("codeswitch-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(label or "").strip():
        add("codeswitch-source-undeclared", "error",
            "text source not declared",
            "declare source (lyric/dua sheet)", "declared")
        complete = False
    if not isinstance(text, str) or not text.strip():
        add("codeswitch-text-undeclared", "error",
            "no exact mixed text declared",
            "declare text verbatim", "declared")
        complete = False
    if not dialect:
        add("codeswitch-dialect-undeclared", "error",
            "no dialect declared for the Arabic spans",
            "declare dialect (msa or egyptian)", "declared")
        complete = False
    elif conv is None:
        add("codeswitch-dialect-unknown", "error",
            "dialect %r declared but spans time only "
            "MSA and Egyptian Arabic" % dialect,
            "declare msa/egyptian, or another front end",
            "declared")
        complete = False
    if text and conv is not None and derived is None:
        add("codeswitch-text-invalid", "error",
            "the declared text/rate does not segment",
            "check text and rate > 0", "declared")
        complete = False
    if derived is not None:
        shipped = measured.get("spans")
        shipped = shipped if isinstance(shipped, list) else []
        joined = "".join(
            str(s.get("text", "")) for s in shipped
            if isinstance(s, dict))
        if joined != text or len(shipped) != len(
                [s for s in shipped
                 if isinstance(s, dict)]):
            add("codeswitch-verbatim-broken", "error",
                "shipped span texts do not reproduce the "
                "declared text verbatim",
                "ship codeswitch_spans(...) verbatim",
                "verbatim")
        offset_bad = 0
        pos = 0
        for s in shipped:
            if not isinstance(s, dict) \
                    or s.get("start") != pos \
                    or not isinstance(s.get("end"), int) \
                    or s["end"] <= pos \
                    or text[pos:s["end"]] != s.get("text"):
                offset_bad += 1
                if isinstance(s, dict) and isinstance(
                        s.get("end"), int):
                    pos = s["end"]
                continue
            pos = s["end"]
        if offset_bad or pos != len(text):
            add("codeswitch-span-offsets", "error",
                "%d shipped span(s) break the offset "
                "tiling of the text" % max(offset_bad, 1),
                "offsets tile [0, len(text)) in order",
                "verbatim")
        if shipped != derived["spans"] \
                or measured.get("switch_points") \
                != derived["switch_points"] \
                or measured.get("duration_s") \
                != derived["duration_s"] \
                or measured.get("switch_count") \
                != derived["switch_count"] \
                or measured.get("arabic_share") \
                != derived["arabic_share"] \
                or measured.get("latin_share") \
                != derived["latin_share"]:
            add("codeswitch-measured-mismatch", "error",
                "shipped spans are not the declared "
                "text's segmentation/timing",
                "ship codeswitch_spans(...) verbatim",
                "timing")
        switches = derived["switch_count"]
        words = derived["word_count"]
        if switches > CODESWITCH_SWITCH_MAX \
                or (words and switches * 2 > words):
            add("codeswitch-switch-density", "error",
                "%d language switches over %d words is "
                "too dense to sing/read" % (switches, words),
                "keep one language per phrase", "density")
        elif switches >= CODESWITCH_SWITCH_WARN:
            add("codeswitch-many-switches", "warning",
                "%d language switches in one line" % switches,
                "check each switch is intentional",
                "density")
        if derived["latin_share"] > CODESWITCH_LATIN_MAX:
            add("codeswitch-latin-heavy", "error",
                "Latin is %.0f%% of words (max %.0f%%): "
                "this production is Arabic-first"
                % (100 * derived["latin_share"],
                   100 * CODESWITCH_LATIN_MAX),
                "translate or trim the English", "balance")
        elif derived["latin_share"] > CODESWITCH_LATIN_WARN:
            add("codeswitch-latin-share", "warning",
                "Latin is %.0f%% of words"
                % (100 * derived["latin_share"]),
                "check the Arabic-first balance", "balance")
        if derived["arabic_words"] \
                and derived["vocal_ratio"] \
                < CODESWITCH_VOCAL_WARN:
            add("codeswitch-unvocalised-arabic", "warning",
                "only %.0f%% of Arabic letters vocalised:"
                " span timing is approximate"
                % (100 * derived["vocal_ratio"]),
                "vocalise the Arabic (tashkeel)", "balance")
        if derived["has_digits"]:
            add("codeswitch-digits-present", "warning",
                "%d digit(s) present: spoken form must "
                "be confirmed" % derived["digit_count"],
                "spell digits as they are sung", "balance")
        if measured.get("sha256") != derived["sha256"]:
            add("codeswitch-sha-mismatch", "error",
                "sha256 does not pin text+spans+switches",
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
        if status not in CODESWITCH_STATUSES:
            add("codeswitch-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("codeswitch-output-failed", "error",
                "the codeswitch segmentation failed",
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
                "code": "codeswitch-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "codeswitch-accept-unknown-code",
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
        raise ValueError("codeswitch bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    label, text, dialect, rate = _declared(bundle)
    measured = dict(bundle.get("measured") or {})
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": label,
            "text": text,
            "dialect": dialect,
            "rate": rate,
            "status": bundle.get("status",
                                 measured.get("status")),
            "measured": measured,
            "accepted": accepted}


def codeswitch_plan(bundle):
    """خطّط بوابة codeswitch. ``bundle`` هو ``{"film":
    {"name"}, "source": <label>, "text", "dialect",
    "rate", "measured": <مخرج codeswitch_spans>,
    "status", "accepted": [...]}`` (النص/اللهجة/المعدل
    قد تركب في قاموس source). الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا (تبليط حرفي وتوقيت وكثافة وتوازن
    وهاش معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "codeswitch", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "codeswitch_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "codeswitch_verified": verified,
        "facts": facts})
    return normalised


def codeswitch_check(plan):
    """تحقق من قاموس :func:`codeswitch_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "codeswitch":
        raise ValueError("not a codeswitch_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "codeswitch_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "codeswitch_verified": verified,
            "facts": facts,
            "coverage": codeswitch_coverage()}


def codeswitch_report(plan):
    """نتيجة البوابة + عدّ لكل كود لسطر مختلط واحد."""
    result = codeswitch_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = codeswitch_text(plan)
    return result


def codeswitch_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = codeswitch_check(plan)
    lines = ["codeswitch: %d error(s), %d warning(s), "
             "codeswitch_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["codeswitch_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def codeswitch_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    codeswitch_spans تقطّع وتوقّت، وهذه البوابة تحكم على
    التبليط والكثافة والتوازن؛ غناء التبديل يبقى عند
    محرك الصوت ولا يحل محل صوت الدعاء المرجعي."""
    pipeline = [
        ("declared", "covered",
         "الفيلم والمصدر والنص واللهجة معلنة"),
        ("verbatim", "covered",
         "النطاقات تبلّط المدخل تمامًا"),
        ("timing", "covered",
         "نموذج فونيم + مقاطع + أرقام"),
        ("density", "covered",
         "عدد التبديلات وكثافتها محدودان"),
        ("balance", "covered",
         "عربية أولًا والتشكيل مرئي"),
        ("output", "covered",
         "النطاقات معاد اشتقاقها والهاش مثبّت"),
        ("sing", "new",
         "غناء التبديل يبقى عند محرك الصوت"),
    ]
    return {"total": len(CODESWITCH_GUARANTEES),
            "enforced": len(CODESWITCH_GUARANTEES),
            "guarantees": [g[0] for g in CODESWITCH_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {text, dialect?, rate?, film,
    source} فيُقطَّع هنا (mode: "segment")؛ بلا قياس وبلا
    نص تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("codeswitch needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        label, text, dialect, rate = _declared(bundle)
        if text is None:
            raise ValueError(
                "codeswitch needs measured, or text")
        bundle["measured"] = codeswitch_spans(
            text, dialect=dialect or "egyptian", rate=rate)
        bundle.setdefault("dialect", dialect or "egyptian")
        bundle.setdefault("status",
                          bundle["measured"]["status"])
        mode = "segment"
    report = codeswitch_report(codeswitch_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "segment":
        report["spans"] = bundle["measured"]["spans"]
        report["switch_points"] = \
            bundle["measured"]["switch_points"]
        report["measured"] = bundle["measured"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة نطاقات تبديل اللغة: قطّع سطرًا مختلطًا "
        "عربيًا/إنجليزيًا لنطاقات موسومة اللغة تبلّط النص "
        "حرفيًا بإزاحات تامة، ووقّت العربية بالفونيمات "
        "واللاتينية بالمقاطع والأرقام بتقدير معلن، واحكم "
        "على كثافة التبديل وحصة اللاتينية والتشكيل والأرقام "
        "بهاش مثبّت — بخلاف phoneme_timing التي توقّت "
        "العربية وحدها، هذه تحكم على مواضع التبديل نفسها",
        "film{name}, source, text, dialect, rate?, "
        "measured? | text + dialect? + rate?, accepted?"),
}
