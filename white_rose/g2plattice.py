"""بوابة شبكة النطق المرشّحة ودرجة الجودة (film.g2p).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
شبكة ``g2p`` في القلم الحي: بدل قراءة منطوقة واحدة
صامتة الاختيار، كل كلمة تحمل مرشّحي IPA مرتّبين
بتكاليف على نمط ``-log P`` ووسوم قواعد صريحة —
قراءة اللهجة المعلنة (تكلفة صفر)، وقراءة الوقف،
وقراءة اللهجة الأخرى، وللكلمات غير المشكولة إدخالات
حركة غير مكتوبة مُكلَّفة لا تُختار خفية أبدًا.
التكاليف تصبح احتمالات بـsoftmax، وإنتروبيا كل كلمة
وهامش الأفضل/الثاني يقيسان الغموض بصدق. درجة جودة
المواصفة (stub/skeleton/beta/production) ومعدل خطأ
الفونيم المعلن (PER) يسافران مع الشبكة، والبوابة
ترفض الاستعمال الإنتاجي دون درجة beta. فكرة الشبكة
والدرجات مدروسة من نموذج orthography2ipa (Apache-2.0
حسب قائمة PyPI كما دوّنها القلم) — نموذج فقط، لا كود
ولا مواصفات ولا قوائم كلمات منسوخة.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل —
لا ``film.g2p`` ولا شبكة مرشّحين في النواة):
``film.phoneme_timing`` يحوّل النص المشكول إلى مسار
فونيمات موقّت واحد (وهو الأساس المحلي الذي تُبنى
عليه القراءات هنا دون تكراره)، و``film.notation``
يحوّل بين أنظمة التدوين، و``film.diactag`` يحكم على
مقترحات تشكيل، و``film.codeswitch`` يقطّع مقاطع
التبديل اللغوي. هذه وحدها ترتّب بدائل النطق
بتكاليف واحتمالات وتحكم على درجة جودة المواصفة.

- :func:`g2p_lattice_compile` تجميع النص إلى شبكة
  مرشّحين وحقائقها المقيسة وهاش الإثبات.
- :func:`g2p_png_bytes` ورقة شبكة PNG (أعمدة احتمال).
- البوابة ``g2p_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, text, dialect,
  rendered, status, accepted} بست ضمانات: إعلان،
  شبكة، غموض، درجة، صدق، ومخرج معاد اشتقاقه بهاش
  مثبّت. الإعفاءات ``accepted`` بكود دقيق + سبب
  مكتوب؛ التحذير وحده يسحب ``g2p_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

حد صريح: أن تطابق القراءة الأفضل الصوت المرجعي يبقى
حكم الأذن؛ الشبكة تُبقي البدائل القريبة ظاهرة بدل
إخفائها، ولا تولّد صوتًا ولا تحل محل صوت مرجعي.
"""

import hashlib
import io
import json
import math

from .phoneme_timing import PHONEME_DIALECTS, arabic_phoneme_timing

CAPABILITY = "film.g2p"

G2P_GUARANTEES = (
    ("declared", "film, G2P source, licence, tier and "
     "intended use declared"),
    ("lattice", "every word carries ranked IPA candidates "
     "with costs and rule labels, budgets refuse"),
    ("ambiguity", "entropy, margin and ambiguous share "
     "measured; unwritten vowels never silently guessed"),
    ("tier", "quality tier + PER provenance recorded; "
     "production use refused below beta"),
    ("honesty", "unknown characters and weak vocalisation "
     "surfaced, dialect reading declared"),
    ("output", "lattice re-derived, sha pinned, done"),
)
G2P_STATUSES = ("completed", "failed")
G2P_TIERS = ("stub", "skeleton", "beta", "production")
G2P_MIN_WORDS = 3
G2P_MAX_WORDS = 200
G2P_MAX_CHARS = 2000
G2P_MAX_CANDIDATES = 8
G2P_AMBIGUOUS_MAX = 0.60
G2P_AMBIGUOUS_WARN = 0.35
G2P_PER_MAX = 25.0
G2P_PER_WARN = 15.0

# علامات التشكيل: وجود أيٍّ منها يعني أن الكلمة مشكولة
# فلا تُقترح لها حركات غير مكتوبة.
_VOWEL_MARKS = frozenset("ًٌٍَُِّْٰ")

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


def _said(word, dialect, pausal=False):
    """الصورة المنطوقة لكلمة واحدة من المحوّل المحلي."""
    timed = arabic_phoneme_timing(
        word, dialect=dialect, pausal=pausal)
    return timed["words"][0]["said"] if timed["words"] else ""


def _word_candidates(word, dialect):
    """مرشّحو (ipa, cost, rule) مرتّبون لكلمة واحدة:
    المعلنة صفر، الوقف 0.8، اللهجة الأخرى 1.2،
    والحركات غير المكتوبة 1.5/1.8/2.0 لغير المشكولة."""
    other = "egyptian" if dialect == "msa" else "msa"
    said = _said(word, dialect)
    pool = [(said, 0.0, "declared-dialect")]
    pausal = _said(word, dialect, pausal=True)
    if pausal and pausal != said:
        pool.append((pausal, 0.8, "pausal"))
    alt = _said(word, other)
    if alt and alt != said:
        pool.append((alt, 1.2, "other-dialect:" + other))
    if not any(ch in _VOWEL_MARKS for ch in word) \
            and len(said) >= 2:
        for vowel, cost in (("a", 1.5), ("i", 1.8),
                            ("u", 2.0)):
            guess = said[:1] + vowel + said[1:]
            if guess != said:
                pool.append((guess, cost,
                             "unwritten-vowel:" + vowel))
    ranked, seen = [], set()
    for ipa, cost, rule in sorted(
            pool, key=lambda c: (c[1], c[0])):
        if ipa not in seen:
            seen.add(ipa)
            ranked.append((ipa, cost, rule))
    return ranked


def g2p_lattice_compile(text, dialect="msa",
                        tier="production",
                        per_percent=None, source=None,
                        max_candidates=4):
    """جمّع نصًا عربيًا إلى شبكة IPA مرشّحة مرتّبة.

    يرجع لكل كلمة مرشّحين [{ipa, cost, prob, rule}]
    مرتّبين بالتكلفة (prob = softmax(-cost))، وأفضل
    IPA، وإنتروبيا/هامش كل كلمة، ونسبة الغامض، ونسبة
    التشكيل، والحروف المجهولة، والدرجة وPER المعلنين،
    وهل الاستعمال الإنتاجي مسموح (درجة beta/production
    وPER معلن ≤ 25)، وهاش sha256 مثبّت. الميزانيات
    ترفض الإدخال الطويل بدل قصّه."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")
    if len(text) > G2P_MAX_CHARS:
        raise ValueError("text %d chars over the %d budget"
                         % (len(text), G2P_MAX_CHARS))
    dialect_norm = PHONEME_DIALECTS.get(
        str(dialect or "").strip().lower())
    if dialect_norm is None:
        raise ValueError("dialect must be msa or egyptian")
    tier_norm = str(tier or "").strip().lower()
    if tier_norm not in G2P_TIERS:
        raise ValueError("tier must be one of %s"
                         % (", ".join(G2P_TIERS),))
    if per_percent is not None:
        if isinstance(per_percent, bool) or not isinstance(
                per_percent, (int, float)):
            raise ValueError("per_percent must be a number")
        per_percent = float(per_percent)
        if not 0.0 <= per_percent <= 100.0:
            raise ValueError(
                "per_percent %.2f outside 0..100"
                % per_percent)
    if isinstance(max_candidates, bool) or not isinstance(
            max_candidates, int) \
            or not 1 <= max_candidates <= G2P_MAX_CANDIDATES:
        raise ValueError("max_candidates must be 1..%d"
                         % G2P_MAX_CANDIDATES)
    timed = arabic_phoneme_timing(text, dialect=dialect_norm)
    words_in = [w["text"] for w in timed["words"]]
    if len(words_in) > G2P_MAX_WORDS:
        raise ValueError("words %d over the %d budget"
                         % (len(words_in), G2P_MAX_WORDS))
    words, ambiguous = [], 0
    for word in words_in:
        raw = _word_candidates(word, dialect_norm)
        raw = raw[:max_candidates]
        weights = [math.exp(-cost) for _i, cost, _r in raw]
        total = sum(weights) or 1.0
        cands = [{"ipa": ipa, "cost": round(cost, 6),
                  "prob": round(w / total, 6), "rule": rule}
                 for (ipa, cost, rule), w
                 in zip(raw, weights)]
        entropy = -sum(c["prob"] * math.log(c["prob"])
                       for c in cands if c["prob"] > 0)
        margin = (cands[1]["cost"] - cands[0]["cost"]
                  if len(cands) > 1 else None)
        is_amb = (margin is not None and margin < 0.5) \
            or any(c["rule"].startswith("unwritten-vowel")
                   for c in cands)
        ambiguous += 1 if is_amb else 0
        words.append({
            "text": word, "candidates": cands,
            "best": cands[0]["ipa"] if cands else "",
            "entropy": round(entropy, 6) + 0.0,
            "margin": (round(margin, 6)
                       if margin is not None else None),
            "ambiguous": bool(is_amb)})
    count = len(words)
    production_allowed = tier_norm in ("beta", "production") \
        and per_percent is not None \
        and per_percent <= G2P_PER_MAX
    out = {
        "status": "completed",
        "text": text,
        "dialect": dialect_norm,
        "tier": tier_norm,
        "per_percent": per_percent,
        "source": source,
        "words": words,
        "word_count": count,
        "best_ipa": " ".join(w["best"] for w in words),
        "ambiguous_words": ambiguous,
        "ambiguous_share": round(
            ambiguous / count, 6) if count else 0.0,
        "mean_entropy": round(
            sum(w["entropy"] for w in words) / count, 6)
        if count else 0.0,
        "vocal_ratio": timed["vocal_ratio"],
        "unknown": list(timed["unknown"]),
        "production_allowed": bool(production_allowed),
    }
    canonical = json.dumps(out, ensure_ascii=False,
                           sort_keys=True)
    out["sha256"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    return out


def g2p_png_bytes(text, **kwargs):
    """ورقة شبكة: أعمدة تكلفة/احتمال مرشّحي كل كلمة
    وإنتروبيتها من :func:`g2p_lattice_compile`."""
    from PIL import Image, ImageDraw
    compiled = g2p_lattice_compile(text, **kwargs)
    width, height = 960, 420
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((40, 12),
              "g2p lattice: %d word(s), tier %s, "
              "ambiguous %.0f%%, mean entropy %.2f"
              % (compiled["word_count"], compiled["tier"],
                 100 * compiled["ambiguous_share"],
                 compiled["mean_entropy"]),
              fill=(235, 235, 240))
    words = compiled["words"][:24]
    slot = (width - 80) / max(1, len(words))
    for i, word in enumerate(words):
        x = 40 + i * slot
        for j, cand in enumerate(word["candidates"]):
            h = 200 * cand["prob"]
            colour = (90, 200, 140) if j == 0 \
                else (240, 190, 90)
            bx = x + 4 + j * max(6, slot / 5)
            draw.rectangle(
                [bx, 300 - h, bx + max(4, slot / 6), 300],
                fill=colour)
        draw.text((x + 2, 308), "w%d" % (i + 1),
                  fill=(180, 180, 195))
        draw.text((x + 2, 326),
                  "H=%.2f" % word["entropy"],
                  fill=(180, 180, 195))
        if word["ambiguous"]:
            draw.text((x + 2, 344), "AMBIG",
                      fill=(220, 90, 90))
    draw.text((40, 380),
              "candidate probability bars (green = best); "
              "costs are -log P style, rules labelled "
              "in the JSON lattice",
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
        "word_count", "ambiguous_share", "mean_entropy",
        "vocal_ratio", "tier", "production_allowed",
        "sha256")}
    if not str(film.get("name", "") or "").strip():
        add("g2p-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("g2p-source-undeclared", "error",
            "G2P source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("g2p-licence-unknown", "error",
            "G2P licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the G2P spec",
            "declared")
        complete = False
    tier = str(source.get("tier", "") or "").strip().lower()
    use = str(source.get("use", "") or "").strip().lower()
    if tier not in G2P_TIERS:
        add("g2p-tier-unknown", "error",
            "quality tier %r is not stub/skeleton/beta/"
            "production" % (source.get("tier"),),
            "declare the spec quality tier honestly",
            "tier")
        complete = False
    elif use == "production" \
            and tier in ("stub", "skeleton"):
        add("g2p-production-below-tier", "error",
            "production use of a %s-tier spec is refused"
            % tier,
            "raise the spec to beta/production or keep "
            "this lattice as a draft", "tier")
        complete = False
    elif use == "production" and tier == "beta":
        add("g2p-beta-production", "warning",
            "beta-tier spec used for production",
            "listen to every word before shipping",
            "tier")
    per = source.get("per_percent")
    if per is None:
        add("g2p-per-undeclared", "warning",
            "phone error rate not declared; accuracy "
            "caveat is missing",
            "declare source.per_percent from the "
            "scoreboard", "tier")
    elif isinstance(per, (int, float)) \
            and not isinstance(per, bool):
        if float(per) > G2P_PER_MAX:
            add("g2p-per-high", "error",
                "declared phone error %.1f%% over the "
                "%.0f%% production ceiling"
                % (float(per), G2P_PER_MAX),
                "this spec mispronounces too much to "
                "ship", "tier")
            complete = False
        elif float(per) > G2P_PER_WARN:
            add("g2p-per-elevated", "warning",
                "declared phone error %.1f%% is elevated"
                % float(per),
                "check the lattice against the audio",
                "tier")
    try:
        proof = g2p_lattice_compile(
            d.get("text"), dialect=d.get("dialect", "msa"),
            tier=tier if tier in G2P_TIERS else "production",
            per_percent=per if isinstance(
                per, (int, float))
            and not isinstance(per, bool) else None,
            source=source)
    except (ValueError, TypeError, ImportError) as exc:
        proof = None
        add("g2p-invalid-input", "error", str(exc),
            "fix the text/spec inside the lattice "
            "contract", "lattice")
        complete = False
    if proof is not None:
        if proof["word_count"] < G2P_MIN_WORDS:
            add("g2p-too-few-words", "error",
                "only %d word(s); a lattice needs at "
                "least %d" % (proof["word_count"],
                              G2P_MIN_WORDS),
                "compile a real line, not a fragment",
                "lattice")
            complete = False
        if rendered.get("sha256") != proof["sha256"]:
            add("g2p-rendered-mismatch", "error",
                "shipped lattice is not the re-derived "
                "g2p_lattice_compile output",
                "ship g2p_lattice_compile(...) verbatim",
                "output")
            complete = False
        elif any(rendered.get(key) != proof[key]
                 for key in ("word_count",
                             "ambiguous_share",
                             "mean_entropy", "best_ipa",
                             "words")):
            add("g2p-measured-mismatch", "error",
                "shipped lattice facts differ from the "
                "re-derived measurements",
                "ship the measured facts verbatim",
                "output")
            complete = False
        if proof["unknown"]:
            add("g2p-unknown-chars", "error",
                "unknown character(s) %s never converted"
                % (", ".join(proof["unknown"]),),
                "fix the text or extend the letter table",
                "honesty")
            complete = False
        if proof["ambiguous_share"] > G2P_AMBIGUOUS_MAX:
            add("g2p-ambiguous-high", "error",
                "%.0f%% of words are ambiguous (max %.0f%%)"
                % (100 * proof["ambiguous_share"],
                   100 * G2P_AMBIGUOUS_MAX),
                "vocalise the text or pick readings by "
                "hand", "ambiguity")
            complete = False
        elif proof["ambiguous_share"] > G2P_AMBIGUOUS_WARN:
            add("g2p-ambiguous-many", "warning",
                "%.0f%% of words are ambiguous"
                % (100 * proof["ambiguous_share"],),
                "review the close candidates by ear",
                "ambiguity")
        if proof["vocal_ratio"] < 0.50:
            add("g2p-weak-vocalisation", "warning",
                "vocalisation %.0f%%; unwritten vowels "
                "are costed guesses in the lattice"
                % (100 * proof["vocal_ratio"],),
                "vocalise before trusting the best "
                "reading", "honesty")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in G2P_STATUSES:
            add("g2p-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("g2p-output-failed", "error",
                "the G2P lattice job failed",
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
                "code": "g2p-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "g2p-accept-unknown-code",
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
        raise ValueError("g2p bundle must be a dict")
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
            "text": d.get("text"),
            "dialect": d.get("dialect", "msa"),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def g2p_plan(d):
    """خطّط بوابة شبكة g2p ودرجة الجودة (نموذج
    orthography2ipa — نموذج فقط). ``d`` هي
    {"film": {"name"}, "source": {"engine", "licence",
    "tier", "per_percent", "use"}, "text", "dialect",
    "rendered": <مخرج g2p_lattice_compile>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا (الشبكة والغموض والهاش معاد
    اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "g2p", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "g2p_ready": errors == 0 and complete and verified,
        "complete": complete,
        "g2p_verified": verified,
        "facts": facts})
    return normalised


def g2p_check(plan):
    """تحقق من قاموس :func:`g2p_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "g2p":
        raise ValueError("not a g2p_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "g2p_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "g2p_verified": verified,
            "facts": facts,
            "coverage": g2p_coverage()}


def g2p_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = g2p_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = g2p_text(plan)
    return result


def g2p_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = g2p_check(plan)
    lines = ["g2p: %d error(s), %d warning(s), "
             "g2p_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["g2p_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def g2p_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج
    صريحة: g2p_lattice_compile يرتّب مرشّحي IPA
    بتكاليف ووسوم قواعد حقًا، ويقيس الإنتروبيا/
    الهامش/الغموض ويسجّل الدرجة وPER؛ أن تطابق
    القراءة الأفضل الصوت المرجعي يبقى عمل الأذن —
    الشبكة تُبقي البدائل القريبة ظاهرة بدل إخفائها."""
    pipeline = [
        ("declared", "covered",
         "film, engine, licence, tier, use declared"),
        ("lattice", "covered",
         "ranked IPA candidates, costs, rule labels, "
         "budgets refuse"),
        ("ambiguity", "covered",
         "entropy/margin/ambiguous share measured"),
        ("tier", "covered",
         "tier + PER recorded, production refused "
         "below beta"),
        ("honesty", "covered",
         "unknown chars + weak vocalisation surfaced"),
        ("output", "covered", "lattice re-derived, sha "
         "pinned"),
    ]
    return {"total": len(G2P_GUARANTEES),
            "enforced": len(G2P_GUARANTEES),
            "guarantees": [g[0] for g in G2P_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {film, source, text, dialect?}
    فيُجمَّع الشبكة هنا (mode: "measure")؛ بلا مخرج
    وبلا نص تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("g2p needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("text"):
            raise ValueError(
                "g2p needs rendered, or text")
        source = bundle.get("source") \
            if isinstance(bundle.get("source"), dict) else {}
        tier = source.get("tier", "production")
        per = source.get("per_percent")
        bundle["rendered"] = g2p_lattice_compile(
            bundle["text"],
            dialect=bundle.get("dialect", "msa"),
            tier=tier if tier in G2P_TIERS else "production",
            per_percent=per if isinstance(
                per, (int, float))
            and not isinstance(per, bool) else None,
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = g2p_report(g2p_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة شبكة النطق المرشّحة ودرجة الجودة: كل "
        "كلمة مرشّحو IPA مرتّبون بتكاليف ووسوم قواعد "
        "(المعلنة، الوقف، اللهجة الأخرى، حركات غير "
        "مكتوبة مُكلَّفة لا تُختار خفية) واحتمالات "
        "softmax وإنتروبيا وهامش ونسبة غموض، ودرجة "
        "جودة المواصفة وPER يسافران مع الشبكة — "
        "الاستعمال الإنتاجي دون beta مرفوض؛ بخلاف "
        "مسار الفونيمات الواحد، هذه تُبقي بدائل "
        "النطق ظاهرة وتحكم عليها",
        "film{name}, source{engine,licence,tier,"
        "per_percent,use}, text, dialect?, rendered? "
        "| text, accepted?"),
}
