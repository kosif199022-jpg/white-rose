"""بوابة خلفية TTS فصحى صغيرة (film.tinyvoca).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``tinyvoca`` في القلم الحي: طلب خلفية TTS
فصحى يُجمَّع ويُفحص — أرقام تُوسَّع بقواعد محلية
قبل الفونمة وتُدرَج أبدًا لا صامتة، وتغطية تشكيل
مقيسة والرقيقة بلا مشكِّل تحجب، وفصحى فقط (نص
لهجة يُرفض ويُوجَّه لخلفية لهجة)، وقطع جُمل
محدودة وميزانية عينات 24kHz لكل قطعة، وعلم
مسودة فقط أبدًا لا يستبدل صوت دعاء مرجعي. فكرة
oddadmix/tiny-voca-arabic مدروسة منها (Apache-2.0
حسب البطاقة كما دوّنها القلم: TTS فصحى صغير
24kHz صوت اصطناعي واحد/ثمانية، WER ‏3.40) —
نموذج فقط، لا أوزان ولا كود واجهة ولا صوت
منسوخ أو مطلوب، ومسار الفونيمات من
phoneme_timing المحلي.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.phoneme_timing`` يبني مسار
فونيمات، و``film.rawi`` يثبّت لهجة نموذج كلام؛
هذه وحدها تجمّع طلب TTS فصحى كاملًا (توسيع
أرقام/تشكيل/قطع/عينات) وتحكم عليه.

- :func:`tinyvoca_compile` تجميع الطلب وحقائقه
  وهاشه.
- :func:`tinyvoca_png_bytes` ورقة طلب PNG.
- البوابة ``tinyvoca_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, wer, text,
  voice, dialect, sample_rate, diacritizer, rate,
  rendered, status, accepted, replaces_reference}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: صوت مسودة اصطناعي، أبدًا لا بديل عن
صوت مرجعي؛ أن النطق صواب يبقى محصورًا بـWER
المعلن وحكم الأذن.
"""

import hashlib
import io
import json
import re

from .phoneme_timing import arabic_phoneme_timing

CAPABILITY = "film.tinyvoca"

TINYVOCA_GUARANTEES = (
    ("declared", "film, model, licence, voice declared; "
     "weights never embedded by the gate"),
    ("frontend", "numbers expanded by Pen rules before "
     "phonemizing; expansions listed, never silent"),
    ("diacritics", "vocalisation coverage measured; thin "
     "coverage without a diacritizer blocks"),
    ("msa", "MSA only; dialect text refused, routed to a "
     "dialect backend instead of misread"),
    ("chunks", "sentence chunks bounded; duration and "
     "24 kHz sample budget estimated per chunk"),
    ("output", "request re-derived, sha pinned, draft-only "
     "flag set; never replaces reference audio"),
)
TINYVOCA_STATUSES = ("completed", "failed")
TINYVOCA_SAMPLE_RATE = 24000
TINYVOCA_VOICES = ("a000", "assistant-f", "assistant-m",
                   "news-f", "news-m", "story-f", "story-m",
                   "promo-f", "promo-m")
TINYVOCA_MAX_CHARS = 2000
TINYVOCA_MAX_CHUNK_CHARS = 280
TINYVOCA_MIN_VOCAL = 0.50
TINYVOCA_WARN_VOCAL = 0.80
TINYVOCA_WER_MAX = 15.0
TINYVOCA_WER_WARN = 6.0
_TINYVOCA_ONES = ("صِفْر", "وَاحِد", "اِثْنَان", "ثَلَاثَة",
                  "أَرْبَعَة", "خَمْسَة", "سِتَّة", "سَبْعَة",
                  "ثَمَانِيَة", "تِسْعَة")
_TINYVOCA_TEENS = ("عَشَرَة", "أَحَدَ عَشَرَ", "اِثْنَا عَشَرَ",
                   "ثَلَاثَةَ عَشَرَ", "أَرْبَعَةَ عَشَرَ",
                   "خَمْسَةَ عَشَرَ", "سِتَّةَ عَشَرَ",
                   "سَبْعَةَ عَشَرَ", "ثَمَانِيَةَ عَشَرَ",
                   "تِسْعَةَ عَشَرَ")
_TINYVOCA_TENS = ("", "", "عِشْرُون", "ثَلَاثُون", "أَرْبَعُون",
                  "خَمْسُون", "سِتُّون", "سَبْعُون",
                  "ثَمَانُون", "تِسْعُون")
_TINYVOCA_HUNDREDS = ("", "مِائَة", "مِائَتَان", "ثَلَاثُمِائَة",
                      "أَرْبَعُمِائَة", "خَمْسُمِائَة",
                      "سِتُّمِائَة", "سَبْعُمِائَة",
                      "ثَمَانُمِائَة", "تِسْعُمِائَة")


def _tinyvoca_number_words(n):
    """Arabic cardinal words for 0..999 (own rules)."""
    if n < 10:
        return _TINYVOCA_ONES[n]
    if n < 20:
        return _TINYVOCA_TEENS[n - 10]
    parts = []
    hundreds, rest = divmod(n, 100)
    if hundreds:
        parts.append(_TINYVOCA_HUNDREDS[hundreds])
    if rest:
        if rest < 10:
            parts.append(_TINYVOCA_ONES[rest])
        elif rest < 20:
            parts.append(_TINYVOCA_TEENS[rest - 10])
        else:
            tens, ones = divmod(rest, 10)
            if ones:
                parts.append(_TINYVOCA_ONES[ones] + " وَ"
                             + _TINYVOCA_TENS[tens])
            else:
                parts.append(_TINYVOCA_TENS[tens])
    return " وَ".join(parts)


def tinyvoca_compile(text, voice="a000", dialect="msa",
                     sample_rate=TINYVOCA_SAMPLE_RATE,
                     diacritizer=None, rate=1.0,
                     max_chunk_chars=TINYVOCA_MAX_CHUNK_CHARS):
    """Compile one tiny-voca-style TTS backend request.

    Expands integer numbers 0..999 to vocalised Arabic words
    (larger/decimal numbers raise -- never guessed), measures
    diacritic coverage, builds the phoneme track with
    :func:`arabic_phoneme_timing`, splits into sentence
    chunks of at most *max_chunk_chars*, and estimates the
    24 kHz sample budget. Returns the request dict with
    ``draft_only`` True and a sha256 pin. Raises ValueError
    on bad input, unknown voice, non-MSA dialect, or a
    sample rate the backend does not emit."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be non-empty")
    if len(text) > TINYVOCA_MAX_CHARS:
        raise ValueError("text over budget: %d chars"
                         % len(text))
    voice = str(voice or "").strip().lower()
    if voice not in TINYVOCA_VOICES:
        raise ValueError("unknown voice %r" % (voice,))
    if str(dialect or "").strip().lower() not in (
            "msa", "ar", "fusha"):
        raise ValueError(
            "tiny-voca is MSA only; dialect %r must route "
            "to a dialect backend" % (dialect,))
    if int(sample_rate) != TINYVOCA_SAMPLE_RATE:
        raise ValueError("backend emits %d Hz only"
                         % TINYVOCA_SAMPLE_RATE)
    max_chunk_chars = int(max_chunk_chars)
    if not 40 <= max_chunk_chars <= 1000:
        raise ValueError("max_chunk_chars must be 40..1000")
    expansions = []

    def _expand(match):
        token = match.group(0)
        digits = token.translate(str.maketrans(
            "٠١٢٣٤٥٦٧٨٩", "0123456789"))
        if "." in digits or "٫" in token:
            raise ValueError(
                "decimal number %r not expanded; spell it "
                "out" % token)
        value = int(digits)
        if value > 999:
            raise ValueError(
                "number %r over 999 not expanded; spell it "
                "out" % token)
        words = _tinyvoca_number_words(value)
        expansions.append({"token": token, "value": value,
                           "words": words})
        return words

    expanded = re.sub(r"[0-9٠-٩]+(?:[٫.][0-9٠-٩]+)?",
                       _expand, text)
    track = arabic_phoneme_timing(expanded, rate=rate,
                                  dialect="msa")
    sentences = [s.strip() for s in re.split(
        r"(?<=[.؟!])\s+", expanded) if s.strip()]
    chunks, current = [], ""
    for sentence in sentences or [expanded.strip()]:
        pieces = [sentence]
        while len(pieces[-1]) > max_chunk_chars:
            cut = pieces[-1].rfind(
                " ", 0, max_chunk_chars + 1)
            if cut <= 0:
                raise ValueError(
                    "one word over chunk budget %d"
                    % max_chunk_chars)
            pieces[-1], tail = (pieces[-1][:cut],
                                pieces[-1][cut + 1:])
            pieces.append(tail)
        for piece in pieces:
            if current and len(current) + 1 + len(piece) \
                    > max_chunk_chars:
                chunks.append(current)
                current = piece
            else:
                current = (current + " " + piece).strip()
    if current:
        chunks.append(current)
    chunk_rows = []
    for chunk in chunks:
        sub = arabic_phoneme_timing(chunk, rate=rate,
                                    dialect="msa")
        chunk_rows.append({
            "text": chunk, "chars": len(chunk),
            "words": sub["word_count"],
            "phonemes": sub["phoneme_count"],
            "duration_s": sub["total_s"],
            "samples": int(round(
                sub["total_s"] * TINYVOCA_SAMPLE_RATE))})
    result = {
        "model": "tiny-voca-arabic",
        "voice": voice, "dialect": "msa",
        "sample_rate": TINYVOCA_SAMPLE_RATE,
        "diacritizer": diacritizer,
        "text": text, "expanded_text": expanded,
        "expansions": expansions,
        "vocal_ratio": track["vocal_ratio"],
        "unknown": track["unknown"],
        "phoneme_count": track["phoneme_count"],
        "word_count": track["word_count"],
        "said": track["said"],
        "duration_s": track["total_s"],
        "samples": int(round(
            track["total_s"] * TINYVOCA_SAMPLE_RATE)),
        "chunks": chunk_rows,
        "chunk_count": len(chunk_rows),
        "draft_only": True,
        "replaces_reference": False,
    }
    result["sha256"] = hashlib.sha256(json.dumps(
        result, ensure_ascii=False, sort_keys=True,
    ).encode("utf-8")).hexdigest()
    return result


def tinyvoca_png_bytes(text, **kwargs):
    """Request sheet: voice, chunks, phoneme timeline."""
    from PIL import Image, ImageDraw
    req = tinyvoca_compile(text, **kwargs)
    width, height = 960, 420
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((40, 12),
              "tiny-voca draft: voice %s, %d chunk(s), "
              "%.2fs @ %d Hz" % (req["voice"],
                                 req["chunk_count"],
                                 req["duration_s"],
                                 req["sample_rate"]),
              fill=(235, 235, 240))
    draw.rectangle([40, 70, width - 40, 130],
                   fill=(90, 200, 140))
    draw.text((56, 92),
              "DRAFT ONLY - never replaces reference audio",
              fill=(16, 16, 20))
    y = 160
    for chunk in req["chunks"][:6]:
        bar = int(700 * chunk["duration_s"]
                  / max(req["duration_s"], 0.001))
        draw.rectangle([40, y, 40 + max(bar, 8), y + 18],
                       fill=(110, 160, 230))
        draw.text((760, y), "%.2fs" % chunk["duration_s"],
                  fill=(180, 180, 195))
        y += 30
    draw.text((40, height - 44),
              "%d phoneme(s), vocal %.2f, sha256 %s"
              % (req["phoneme_count"], req["vocal_ratio"],
                 req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _tinyvoca_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("tinyvoca-film-undeclared", "error",
            "film name not declared",
            "declare film {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence not in ("apache-2.0", "apache 2.0"):
        add("tinyvoca-licence", "error",
            "licence %r is not the declared Apache-2.0"
            % (d.get("licence"),),
            "declare the model licence; weights stay "
            "outside the Pen")
    if d.get("replaces_reference"):
        add("tinyvoca-replaces-reference", "error",
            "draft voice claimed to replace reference "
            "audio",
            "draft only; reference dua audio stays",
            "output")
    wer = d.get("wer")
    if wer is None:
        add("tinyvoca-wer-undeclared", "warning",
            "backend WER not declared",
            "declare the leaderboard WER", "declared")
    elif not isinstance(wer, (int, float)) \
            or isinstance(wer, bool) or wer < 0:
        add("tinyvoca-wer-invalid", "error",
            "WER %r invalid" % (wer,),
            "declare a numeric WER", "declared")
    elif wer > TINYVOCA_WER_MAX:
        add("tinyvoca-wer-high", "error",
            "WER %.2f over %.1f" % (wer, TINYVOCA_WER_MAX),
            "pick a stronger backend", "declared")
    elif wer > TINYVOCA_WER_WARN:
        add("tinyvoca-wer-warn", "warning",
            "WER %.2f over %.1f" % (wer, TINYVOCA_WER_WARN),
            "draft intelligibility at risk", "declared")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = tinyvoca_compile(
            d.get("text"), voice=d.get("voice") or "a000",
            dialect=d.get("dialect") or "msa",
            sample_rate=d.get("sample_rate")
            or TINYVOCA_SAMPLE_RATE,
            diacritizer=d.get("diacritizer"),
            rate=d.get("rate") or 1.0)
    except (ValueError, TypeError) as exc:
        add("tinyvoca-invalid-input", "error", str(exc),
            "supply MSA text the frontend can compile",
            "frontend")
        proof = None
    if proof is not None:
        facts = {k: proof[k] for k in (
            "voice", "chunk_count", "phoneme_count",
            "word_count", "duration_s", "samples",
            "vocal_ratio", "sha256")}
        if proof["vocal_ratio"] < TINYVOCA_MIN_VOCAL \
                and not proof["diacritizer"]:
            add("tinyvoca-thin-diacritics", "error",
                "vocalisation %.2f under %.2f with no "
                "diacritizer declared"
                % (proof["vocal_ratio"],
                   TINYVOCA_MIN_VOCAL),
                "declare a diacritizer or vocalise the "
                "text", "diacritics")
        elif proof["vocal_ratio"] < TINYVOCA_WARN_VOCAL:
            add("tinyvoca-thin-diacritics-warn", "warning",
                "vocalisation %.2f under %.2f"
                % (proof["vocal_ratio"],
                   TINYVOCA_WARN_VOCAL),
                "check the diacritizer output",
                "diacritics")
        if proof["expansions"]:
            add("tinyvoca-numbers-expanded", "warning",
                "%d number(s) expanded: %s"
                % (len(proof["expansions"]),
                   ", ".join(e["token"] + "->"
                             + e["words"]
                             for e in proof["expansions"])),
                "confirm the spoken form", "frontend")
        if proof["unknown"]:
            add("tinyvoca-unknown-chars", "warning",
                "unknown character(s): %s"
                % "".join(proof["unknown"][:12]),
                "remove or spell them out", "frontend")
        if proof["duration_s"] > 60:
            add("tinyvoca-long-draft", "warning",
                "draft %.1fs over 60s"
                % proof["duration_s"],
                "split the narration", "chunks")
        if complete:
            if rendered != proof:
                add("tinyvoca-rendered-mismatch", "error",
                    "rendered request differs from "
                    "tinyvoca_compile output",
                    "ship tinyvoca_compile(...) verbatim",
                    "output")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TINYVOCA_STATUSES:
        add("tinyvoca-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "output")
    elif status == "failed":
        add("tinyvoca-output-failed", "error",
            "synthesis marked failed",
            "re-run; do not ship a failed draft", "output")
    return findings, complete, verified, facts


def _tinyvoca_apply_accepted(raw, accepted):
    final, waived = [], []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "tinyvoca-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "tinyvoca-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _tinyvoca_evaluate(d):
    raw, complete, verified, facts = \
        _tinyvoca_raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _tinyvoca_apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _tinyvoca_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("tinyvoca bundle must be a dict")
    return {"film": d.get("film"),
            "licence": d.get("licence"),
            "wer": d.get("wer"),
            "text": d.get("text"),
            "voice": d.get("voice") or "a000",
            "dialect": d.get("dialect") or "msa",
            "sample_rate": d.get("sample_rate")
            or TINYVOCA_SAMPLE_RATE,
            "diacritizer": d.get("diacritizer"),
            "rate": d.get("rate") or 1.0,
            "replaces_reference":
                bool(d.get("replaces_reference")),
            "rendered": d.get("rendered"),
            "status": d.get("status", "completed"),
            "accepted": d.get("accepted") or []}


def tinyvoca_plan(d):
    """Plan the tiny-voca backend gate. ``d`` is {"film":
    {"name"}, "licence", "wer", "text", "voice", "dialect",
    "sample_rate", "diacritizer", "rate",
    "replaces_reference", "rendered":
    <tinyvoca_compile output>, "status", "accepted": [...]}.
    Ready needs zero errors AND completeness AND
    verification (request + sha re-derived)."""
    normalised = _tinyvoca_normalise(d)
    findings, waived, complete, verified, facts = \
        _tinyvoca_evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "tinyvoca", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "tinyvoca_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "tinyvoca_verified": verified,
        "facts": facts})
    return normalised


def tinyvoca_check(plan):
    """Validate a :func:`tinyvoca_plan` dict; findings are
    re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "tinyvoca":
        raise ValueError("not a tinyvoca_plan dict")
    findings, waived, complete, verified, facts = \
        _tinyvoca_evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "tinyvoca_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "tinyvoca_verified": verified,
            "facts": facts,
            "coverage": tinyvoca_coverage()}


def tinyvoca_report(plan):
    """Gate result + per-code counts for one job."""
    result = tinyvoca_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = tinyvoca_text(plan)
    return result


def tinyvoca_text(plan):
    """One-line summary + one line per finding."""
    result = tinyvoca_check(plan)
    lines = ["tinyvoca: %d error(s), %d warning(s), "
             "tinyvoca_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["tinyvoca_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def tinyvoca_coverage():
    """The six tinyvoca guarantees, all enforced, plus
    honest pipeline coverage: the Pen compiles the request
    (numbers, coverage, phonemes, chunks, sample budget);
    the ONNX weights themselves stay outside and no audio
    is synthesised or claimed by the gate."""
    return {"total": len(TINYVOCA_GUARANTEES),
            "enforced": len(TINYVOCA_GUARANTEES),
            "guarantees": [g[0] for g in TINYVOCA_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence, voice, WER"},
                {"stage": "frontend", "status": "covered",
                 "note": "numbers expanded, listed"},
                {"stage": "diacritics", "status": "covered",
                 "note": "coverage measured, thin blocks"},
                {"stage": "msa", "status": "covered",
                 "note": "dialect refused, routed away"},
                {"stage": "chunks", "status": "covered",
                 "note": "bounded chunks, sample budget"},
                {"stage": "output", "status": "covered",
                 "note": "re-derived, sha pinned, "
                         "draft-only"}]}



def _handler(payload):
    """حزمة كاملة، أو {film, licence, wer, text, ...}
    فيُجمَّع هنا (mode: "measure")؛ بلا مخرج وبلا
    نص تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("tinyvoca needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("text"):
            raise ValueError(
                "tinyvoca needs rendered, or text")
        bundle["rendered"] = tinyvoca_compile(
            bundle["text"],
            voice=bundle.get("voice", "a000"),
            dialect=bundle.get("dialect", "msa"),
            sample_rate=bundle.get("sample_rate", 24000),
            diacritizer=bundle.get("diacritizer"),
            rate=bundle.get("rate", 1.0))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = tinyvoca_report(tinyvoca_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة خلفية TTS فصحى صغيرة: طلب يُجمَّع "
        "بتوسيع أرقام محلي مدرج وتغطية تشكيل مقيسة "
        "وفصحى فقط وقطع جُمل محدودة وميزانية عينات "
        "24kHz وعلم مسودة فقط أبدًا لا يستبدل صوتًا "
        "مرجعيًا — تحكم على طلب التوليف نفسه قبل "
        "الشحن",
        "film{name}, licence, wer?, text, voice?, "
        "dialect?, sample_rate?, diacritizer?, "
        "rate?, rendered? | text, accepted?"),
}
