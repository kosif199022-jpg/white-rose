"""بوابة توجيه ترجمة تبديل اللغة كلمةً كلمة (film.darija).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``darija-word-captions`` في القلم الحي (نموذج فقط؛ لا كود
منسوخ، ومسارات STT المدفوعة المستضافة مستبعدة): كلام
يبدّل اللغة وسط الجملة (دارجة/عربية + فرنسية + إنجليزية)
لا يوقّته مُحاذٍ واحد؛ كل كلمة تحمل لغتها، وتُوجَّه إلى
مُحاذي لغتها، وتحفظ خطّها — العربية تبقى عربية واللاتينية
تبقى لاتينية، ولا تُنقحر أبدًا لإرضاء نموذج واحد. الخط
اللاتيني وحده لا يفرّق الفرنسية عن الإنجليزية، فالكلمة
اللاتينية يجب أن تعلن لغتها والموجّه يرفض التخمين.

الفرق عن القدرات القريبة: ``film.codeswitch`` يقطّع نصًا
غير مؤقّت ويقدّر مدد النطاقات، و``film.word_caption``
يجمّع توقيتات كلمات إلى VTT (ويُبنى عليه هنا لكتابة
الترجمة دون تكرار، كما يُبنى تصنيف الحروف على
``codeswitch`` المحلي)؛ هذه تحكم على توجيه لغة كل كلمة
مؤقّتة جاهزة إلى مُحاذيها.

- :func:`codeswitch_caption_route` توجيه الكلمات المؤقّتة
  إلى مُحاذيات لكل لغة وتجميع ترجمة حرفية وهاش مثبّت.
- :func:`darija_png_bytes` ورقة توجيه PNG ملوّنة باللغة.
- البوابة ``darija_plan/check/report/text/coverage`` تحكم
  على الحزمة {film, source, words, aligners, duration_s,
  rendered, status, accepted} بست ضمانات: إعلان، لغة،
  توجيه، خط، ترجمة، ومخرج معاد اشتقاقه بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``darija_verified`` وبالتالي الجاهزية، حتى
  لو أُعفي.

حد صريح: صحة اللغات والتوقيتات المعلنة نفسها تبقى عمل
الـSTT/المُحاذيات؛ البوابة تثبت التوجيه وحفظ الخط
والترجمة الحرفية وإعادة الاشتقاق.
"""

import hashlib
import io
import json

from .codeswitch import _char_class
from .word_caption import word_caption_compile

CAPABILITY = "film.darija"

DARIJA_GUARANTEES = (
    ("declared", "film, router source and licence declared"),
    ("language", "every word's language declared or honestly "
     "inferred from script; Latin never guessed"),
    ("routing", "every word routed to its language's aligner; "
     "misroutes refused"),
    ("script", "script preserved per word, never transliterated"),
    ("captions", "captions carry every word verbatim, in order"),
    ("output", "routing re-derived, sha pinned, done"),
)
DARIJA_STATUSES = ("completed", "failed")
DARIJA_MIN_WORDS = 3
DARIJA_MAX_WORDS = 2000
DARIJA_SWITCH_WARN = 6
DARIJA_SWITCH_MAX = 12
DARIJA_LATIN_WARN = 0.50
DARIJA_LANG_ALIASES = {
    "ar": "ar", "ara": "ar", "arabic": "ar", "darija": "ar",
    "ar-eg": "ar", "ar-ma": "ar", "arz": "ar", "ary": "ar",
    "fr": "fr", "fra": "fr", "french": "fr",
    "en": "en", "eng": "en", "english": "en",
    "num": "num", "digits": "num",
}
DARIJA_LANG_SCRIPT = {"ar": "arabic", "fr": "latin",
                      "en": "latin", "num": "digits"}

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    return float(value)


def _licence_ok(value):
    text = str(value or "").strip().lower()
    return bool(text) and any(
        text == ok or text.startswith(ok + " ")
        or text.startswith(ok + "(")
        for ok in _OK_LICENCES)


def _word_script(text):
    """خط الكلمة من أصناف حروفها؛ المختلط يبقى mixed."""
    classes = {_char_class(ch) for ch in text}
    classes.discard("other")
    if not classes:
        return "other"
    if len(classes) == 1:
        return classes.pop()
    return "mixed"


def _registry(aligners):
    """سجل المُحاذيات مُطبَّعًا: لغة قانونية -> {model,
    licence}؛ اللغة المجهولة أو النموذج الفارغ يُرفضان."""
    if not isinstance(aligners, dict) or not aligners:
        raise ValueError("aligners registry must be a dict")
    registry = {}
    for raw_lang, spec in aligners.items():
        lang = DARIJA_LANG_ALIASES.get(
            str(raw_lang or "").strip().lower())
        if lang is None:
            raise ValueError("unknown aligner language %r"
                             % (raw_lang,))
        if isinstance(spec, dict):
            model = str(spec.get("model", "") or "").strip()
            licence = spec.get("licence")
        else:
            model = str(spec or "").strip()
            licence = None
        if not model:
            raise ValueError(
                "aligner for %s has no model" % lang)
        registry[lang] = {"model": model, "licence": licence}
    return registry


def _resolve_lang(index, text, script, declared):
    """(lang, inferred): المعلنة أولًا (أسماء بديلة
    مُطبَّعة: darija/ar-MA -> ar)، وإلا استنتاج فقط حيث
    الخط لا لبس فيه (عربي -> ar، أرقام -> num)؛ اللاتينية
    بلا إعلان ترفع لأن الخط لا يفرّق الفرنسية عن
    الإنجليزية."""
    if declared is not None and str(declared).strip() != "":
        lang = DARIJA_LANG_ALIASES.get(
            str(declared).strip().lower())
        if lang is None:
            raise ValueError(
                "word %d language %r unknown"
                % (index, declared))
        return lang, False
    if script == "arabic":
        return "ar", True
    if script == "digits":
        return "num", True
    if script == "latin":
        raise ValueError(
            "word %d %r is Latin script with no declared "
            "language: script cannot tell French from "
            "English, declare lang" % (index, text))
    raise ValueError(
        "word %d %r has %s script: declare lang and "
        "keep one script per word" % (index, text, script))


def codeswitch_caption_route(words, aligners, duration_s=None,
                             source=None):
    """وجّه كلمات ترجمة مؤقّتة مبدّلة اللغة إلى مُحاذيات
    لكل لغة وجمّع ترجمة حرفية.

    ``words`` هي [{word|text, lang?, start_s|start,
    end_s|end, aligner?}]؛ ``aligners`` يربط اللغة بـ
    {model, licence} (أو اسم نموذج). يجب أن يطابق الخط
    اللغة (ar=arabic، fr/en=latin، num=digits) — الكلمة
    المنقحرة أو مختلطة الخط ترفع بدل أن تُصلَح. كل لغة
    مستخدمة تحتاج مُحاذيًا مسجلًا (الأرقام بلا مُحاذٍ)،
    وكلمة تسمّي مُحاذيها يجب أن تسمّي الموجَّه إليه.
    التوقيتات مرتبة غير متداخلة وداخل ``duration_s`` إن
    أُعطي. يرجع سجلات لكل كلمة بلغة/خط/مُحاذٍ، وجريانات
    اللغة، وعدد التبديلات، وعدّات/حصص لكل لغة، وWebVTT
    حرفيًا، وهاش sha256.
    """
    if not isinstance(words, (list, tuple)) \
            or len(words) < DARIJA_MIN_WORDS:
        raise ValueError("need >=%d words" % DARIJA_MIN_WORDS)
    if len(words) > DARIJA_MAX_WORDS:
        raise ValueError(">%d words (budget)"
                         % DARIJA_MAX_WORDS)
    registry = _registry(aligners)
    duration = None
    if duration_s is not None:
        duration = _num(duration_s, "duration_s")
        if duration <= 0:
            raise ValueError("duration_s must be positive")
    records, prev_end = [], None
    for index, raw in enumerate(words):
        if not isinstance(raw, dict):
            raise ValueError("word %d must be a dict" % index)
        text = str(raw.get("word", raw.get("text", ""))
                   or "").strip()
        if not text:
            raise ValueError("word %d has no text" % index)
        script = _word_script(text)
        lang, inferred = _resolve_lang(
            index, text, script,
            raw.get("lang", raw.get("language")))
        if script != DARIJA_LANG_SCRIPT[lang]:
            raise ValueError(
                "word %d %r script %s does not match "
                "language %s (expected %s): script is "
                "preserved, never transliterated"
                % (index, text, script, lang,
                   DARIJA_LANG_SCRIPT[lang]))
        routed = registry.get(lang)
        if routed is None and lang == "num":
            routed = {"model": "(digits: no aligner)",
                      "licence": None}
        if routed is None:
            raise ValueError(
                "no aligner registered for language %s "
                "(word %d %r)" % (lang, index, text))
        named = raw.get("aligner")
        if named is not None and str(named).strip() \
                and str(named).strip() != routed["model"]:
            raise ValueError(
                "word %d %r misrouted: named aligner %r, "
                "language %s routes to %r"
                % (index, text, named, lang, routed["model"]))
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
        records.append({
            "index": index, "word": text, "lang": lang,
            "lang_inferred": inferred, "script": script,
            "aligner": routed["model"],
            "start_s": round(start, 3),
            "end_s": round(end, 3)})
    runs = []
    for record in records:
        if runs and runs[-1]["lang"] == record["lang"]:
            runs[-1]["words"].append(record["word"])
            runs[-1]["end_s"] = record["end_s"]
        else:
            runs.append({"lang": record["lang"],
                         "words": [record["word"]],
                         "start_s": record["start_s"],
                         "end_s": record["end_s"]})
    counts = {}
    for record in records:
        counts[record["lang"]] = \
            counts.get(record["lang"], 0) + 1
    latin = counts.get("fr", 0) + counts.get("en", 0)
    captions = word_caption_compile(
        [(r["word"], r["start_s"], r["end_s"])
         for r in records])
    canonical = json.dumps(
        {"records": records, "registry": registry},
        sort_keys=True, ensure_ascii=False)
    return {
        "status": "completed",
        "duration_s": (round(duration, 3)
                       if duration is not None else None),
        "source": source,
        "word_count": len(records),
        "languages": sorted(counts),
        "language_counts": counts,
        "language_shares": {
            lang: round(n / len(records), 4)
            for lang, n in sorted(counts.items())},
        "latin_share": round(latin / len(records), 4),
        "switch_count": len(runs) - 1,
        "runs": runs,
        "records": records,
        "captions_vtt": captions["vtt"],
        "caption_word_count": len(records),
        "sha256": hashlib.sha256(
            canonical.encode("utf-8")).hexdigest(),
    }


def darija_png_bytes(words, aligners, duration_s=None,
                     source=None):
    """ورقة توجيه PNG: صف لكل كلمة، شريط ملوّن باللغة
    (ar أخضر، fr أزرق، en برتقالي، num رمادي) في زمنها
    المقيس، ووسم اللغة يمينًا. حتمية لنفس المدخل."""
    from PIL import Image, ImageDraw
    compiled = codeswitch_caption_route(
        words, aligners, duration_s=duration_s, source=source)
    records = compiled["records"]
    colours = {"ar": (46, 140, 67), "fr": (52, 96, 180),
               "en": (214, 130, 40), "num": (130, 130, 130)}
    width, row_h, top = 900, 34, 56
    height = top + row_h * len(records) + 16
    img = Image.new("RGB", (width, height), (245, 243, 238))
    draw = ImageDraw.Draw(img)
    draw.text((16, 14),
              "code-switch route: %d words, %d switches, "
              "languages %s"
              % (compiled["word_count"],
                 compiled["switch_count"],
                 "/".join(compiled["languages"])),
              fill=(40, 40, 40))
    span = max(compiled["duration_s"]
               or records[-1]["end_s"], 0.001)
    x0, x1 = 90, width - 170
    for i, record in enumerate(records):
        y = top + i * row_h
        draw.text((16, y + 8), "%d" % record["index"],
                  fill=(90, 90, 90))
        bx0 = x0 + (x1 - x0) * record["start_s"] / span
        bx1 = x0 + (x1 - x0) * record["end_s"] / span
        draw.rectangle([bx0, y + 6, max(bx1, bx0 + 3),
                        y + row_h - 8],
                       fill=colours[record["lang"]])
        draw.text((width - 150, y + 8),
                  "%s -> %s" % (record["lang"],
                                record["aligner"][:18]),
                  fill=(40, 40, 40))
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
    aligners = d.get("aligners") if isinstance(d, dict) \
        else None
    duration = d.get("duration_s") if isinstance(d, dict) \
        else None
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    facts = {"word_count": rendered.get("word_count"),
             "switch_count": rendered.get("switch_count"),
             "languages": rendered.get("languages"),
             "latin_share": rendered.get("latin_share"),
             "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("darija-film-undeclared", "error",
            "film not declared", "declare film.name", "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("darija-source-undeclared", "error",
            "router source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("darija-licence-unknown", "error",
            "router licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the router",
            "declared")
        complete = False
    words_ok = True
    if not isinstance(words, (list, tuple)) \
            or len(words) < DARIJA_MIN_WORDS:
        add("darija-too-few-words", "error",
            "need >=%d words" % DARIJA_MIN_WORDS,
            "route the whole caption, language per word",
            "language")
        complete = False
        words_ok = False
    if words_ok:
        try:
            proof = codeswitch_caption_route(
                words, aligners, duration_s=duration,
                source=source)
        except (ValueError, TypeError) as exc:
            proof = None
            text = str(exc)
            if "misrouted" in text \
                    or "no aligner registered" in text:
                code, guarantee = ("darija-misrouted",
                                   "routing")
            elif "script" in text:
                code, guarantee = ("darija-script-mismatch",
                                   "script")
            elif "language" in text:
                code, guarantee = ("darija-language-unknown",
                                   "language")
            else:
                code, guarantee = ("darija-invalid-input",
                                   "language")
            add(code, "error", text,
                "fix the routing inside the code-switch "
                "contract", guarantee)
            complete = False
        if proof is not None:
            if rendered.get("sha256") != proof["sha256"]:
                add("darija-rendered-mismatch", "error",
                    "shipped routing is not the re-derived "
                    "code-switch routing",
                    "ship codeswitch_caption_route(...) "
                    "verbatim", "output")
                complete = False
            elif any(rendered.get(key) != proof[key]
                     for key in ("word_count", "switch_count",
                                 "languages",
                                 "language_counts",
                                 "latin_share",
                                 "captions_vtt")):
                add("darija-measured-mismatch", "error",
                    "shipped routing facts/captions differ "
                    "from the re-derived measurements",
                    "ship the measured facts verbatim",
                    "captions")
                complete = False
            if proof["switch_count"] > DARIJA_SWITCH_MAX:
                add("darija-switch-storm", "error",
                    "%d language switches in one caption"
                    % proof["switch_count"],
                    "the caption switches language faster "
                    "than a reader can follow", "language")
                complete = False
            elif proof["switch_count"] > DARIJA_SWITCH_WARN:
                add("darija-switch-storm", "warning",
                    "%d language switches in one caption"
                    % proof["switch_count"],
                    "check the switches read cleanly",
                    "language")
            if proof["latin_share"] > DARIJA_LATIN_WARN:
                add("darija-latin-heavy", "warning",
                    "%.0f%% of words are Latin script"
                    % (100 * proof["latin_share"]),
                    "an Arabic caption that is mostly Latin "
                    "may be transliteration in disguise",
                    "script")
            if len(proof["languages"]) == 1:
                add("darija-single-language", "warning",
                    "only one language (%s): no code-switch "
                    "to route" % proof["languages"][0],
                    "use the plain word aligner instead",
                    "routing")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in DARIJA_STATUSES:
            add("darija-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("darija-output-failed", "error",
                "the code-switch routing job failed",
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
                "code": "darija-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "darija-accept-unknown-code",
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
        raise ValueError("darija bundle must be a dict")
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
            "aligners": d.get("aligners"),
            "duration_s": d.get("duration_s"),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def darija_plan(d):
    """خطّط بوابة توجيه ترجمة تبديل اللغة (نموذج
    darija-word-captions — نموذج فقط). ``d`` هي
    {"film": {"name"}, "source": {"engine", "licence"},
    "words": [{word, lang?, start_s, end_s, aligner?}],
    "aligners": {lang: {model, licence}}, "duration_s",
    "rendered": <مخرج codeswitch_caption_route>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا (لغة لكل كلمة وتوجيه وحفظ خط وترجمة حرفية
    وهاش معاد اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "darija", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "darija_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "darija_verified": verified,
        "facts": facts})
    return normalised


def darija_check(plan):
    """تحقق من قاموس :func:`darija_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "darija":
        raise ValueError("not a darija_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "darija_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "darija_verified": verified,
            "facts": facts,
            "coverage": darija_coverage()}


def darija_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = darija_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = darija_text(plan)
    return result


def darija_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = darija_check(plan)
    lines = ["darija: %d error(s), %d warning(s), "
             "darija_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["darija_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def darija_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    codeswitch_caption_route يوسم لغة كل كلمة حقًا ويوجّهها
    لمُحاذي لغتها ويرفض النقحرة/الخط المختلط ويجمّع ترجمة
    حرفية؛ صحة اللغات والتوقيتات المعلنة تبقى عمل
    الـSTT/المُحاذيات."""
    pipeline = [
        ("declared", "covered",
         "film and router declared"),
        ("language", "covered",
         "declared or script-inferred, Latin never guessed"),
        ("routing", "covered",
         "per-language aligner, misroutes refused"),
        ("script", "covered", "script preserved per word"),
        ("captions", "covered",
         "every word verbatim, in order"),
        ("output", "covered", "routing re-derived, sha pinned"),
    ]
    return {"total": len(DARIJA_GUARANTEES),
            "enforced": len(DARIJA_GUARANTEES),
            "guarantees": [g[0] for g in DARIJA_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words, aligners, duration_s?, film,
    source} فيُوجَّه هنا (mode: "measure")؛ بلا مخرج وبلا
    كلمات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("darija needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("words"):
            raise ValueError(
                "darija needs rendered, or words")
        bundle["rendered"] = codeswitch_caption_route(
            bundle["words"], bundle.get("aligners"),
            duration_s=bundle.get("duration_s"),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = darija_report(darija_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة توجيه ترجمة تبديل اللغة كلمةً كلمة: كل كلمة "
        "مؤقّتة تحمل لغتها (معلنة، أو مستنتجة من الخط حيث "
        "لا لبس — اللاتينية لا تُخمَّن أبدًا) وتُوجَّه إلى "
        "مُحاذي لغتها وتحفظ خطّها بلا نقحرة، وترجمة WebVTT "
        "حرفية بالترتيب وهاش مثبّت؛ بخلاف تقطيع النص غير "
        "المؤقّت، هذه تحكم على توجيه كلمات مؤقّتة جاهزة",
        "film{name}, source{engine,licence}, words[], "
        "aligners{}, duration_s?, rendered? | words+aligners, "
        "accepted?"),
}
