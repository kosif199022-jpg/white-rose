"""بوابة مكدّس الخطوط البديلة (film.fontstack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``fontstack`` في القلم الحي (هبطت على main بعد ``a71b747``
حتى ``183f14a``): سطر الدعاء/الكلمات يخلط العربية بنجوم
وأهلة وأرقام ولاتيني قد لا يحملها خط العرض، فيسقط الضبط
إلى خط بديل حرفًا حرفًا — والسقوط الساذج يفصل الحرف الأساس
عن تشكيله فيكسر الربط. هنا يُحلّ مكدّس مرتّب ضد النصوص
الدقيقة نفسها: كل عنقود (أساس + علامات) يذهب كاملًا لأول
خط يغطي كل نقاط ترميزه، وتُدمج المقاطع المتجاورة، ويُقاس
التوفو (عنقود لا يغطيه أي خط كاملًا) وحمل كل خط وحصة
البدائل، ويُثبَّت الحل بهاش sha256. البوابة تحكم على
المكدّس والنصوص والحل المُسلَّم: إعلان، صفر توفو، لا فصل
عناقيد، أي خط يحمل عربية عنده init/medi/fina (وmark/mkmk
حين يحمل تشكيلًا)، حصة بدائل محدودة (خط العرض يجب أن يحمل
الكلمات)، خطوط ميتة تُحذَّر، والمخرج معاد اشتقاقه. الفكرة
والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة قياسية فقط، بلا
استيراد من القلم وبلا نسخ حرفي. النص يبقى بترتيبه المنطقي:
لا إعادة تشكيل (reshaping) هنا، التشكيل للمُصيِّر.

الفرق عن القدرات القريبة: ``film.font_qa`` تحكم خطًا واحدًا
ضد النصوص، ``text.font_metrics`` تقيس العرض وتختار بالاسم،
``text.font_match`` تطابق مرجعًا مرسومًا. هذه تضيف طبقة
المكدّس: أي خط يضبط أي عنقود فعلًا حين يخلط السطر
السكريبتات، وهل ما زال خط العرض هو صوت السطر.

- :func:`font_stack_resolve` حلّ المكدّس ضد النصوص وإصدار
  المقاطع والحمل والتوفو وحصة البدائل والهاش.
- البوابة ``fontstack_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source{fonts,texts}, measured,
  accepted} بست ضمانات: إعلان، تغطية، عناقيد، تشكيل،
  ميزانية، ومخرج مكتمل بهاش مثبّت. الإعفاءات ``accepted``
  بكود دقيق + سبب مكتوب؛ التحذير وحده يسحب
  ``fontstack_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: قياس تغطية كل خط (``present``/``features``) يأتي
من ``font_qa_probe`` في ``film.font_qa`` أو إعلان صريح؛ هذه
البوابة تحلّ وتحكم فقط، ولا تشكّل النص ولا تصيّره، ولا
تتحقق من أن الخطوط المعلنة هي ملفات على القرص.
"""

import hashlib
import json

from .font_qa import MARK_FEATURES, SHAPING_FEATURES
from .font_qa import font_qa_probe, font_qa_required

CAPABILITY = "film.fontstack"

FONTSTACK_GUARANTEES = (
    ("declared", "الفيلم والمكدّس المرتّب مُعلنان"),
    ("coverage", "كل عنقود مغطى، صفر توفو"),
    ("clusters", "الأساس+العلامة لا ينفصلان أبدًا"),
    ("shaping", "المقاطع العربية تحتفظ بميزات التشكيل"),
    ("budget", "حصة البدائل محدودة ولا خطوط ميتة"),
    ("output", "الحل معاد اشتقاقه والهاش مثبّت"),
)
FONTSTACK_STATUSES = ("completed", "failed")
FONTSTACK_FALLBACK_WARN = 0.10
FONTSTACK_FALLBACK_MAX = 0.25
FONTSTACK_MAX_FONTS_WARN = 4


def _is_mark(cp):
    return (0x064B <= cp <= 0x065F or cp == 0x0670
            or 0x06D6 <= cp <= 0x06ED
            or 0x0300 <= cp <= 0x036F
            or cp in (0x200C, 0x200D))


def _clusters(text):
    """قسّم النص إلى عناقيد أساس+علامات (ترتيب منطقي)."""
    clusters = []
    for ch in text:
        if clusters and _is_mark(ord(ch)):
            clusters[-1] += ch
        else:
            clusters.append(ch)
    return clusters


def _is_arabic(cp):
    return (0x0600 <= cp <= 0x06FF or 0x0750 <= cp <= 0x077F
            or 0x08A0 <= cp <= 0x08FF)


def _normalise_stack(fonts):
    if not isinstance(fonts, list) or not fonts:
        raise ValueError("fonts must be a non-empty list")
    stack = []
    for font in fonts:
        if not isinstance(font, dict):
            raise ValueError("each font must be a dict")
        family = str(font.get("family", "") or "").strip()
        if not family:
            raise ValueError("each font needs a family")
        present = font.get("present")
        if not isinstance(present, (list, tuple, set)):
            raise ValueError(
                "font %r needs a present codepoint list"
                % family)
        cps = set()
        for cp in present:
            if isinstance(cp, bool) or not isinstance(cp, int) \
                    or cp < 0 or cp > 0x10FFFF:
                raise ValueError(
                    "font %r present has bad codepoint %r"
                    % (family, cp))
            cps.add(cp)
        features = font.get("features") or []
        stack.append({"family": family, "present": cps,
                      "features": sorted(
                          {str(f) for f in features})})
    return stack


def font_stack_resolve(fonts, texts):
    """حلّ مكدّس خطوط مرتّب ضد نصوص دقيقة.

    ``fonts`` عناصر ``{family, present: [codepoint...],
    features: [...]}`` بترتيب السقوط (``present`` هي مجموعة
    ``font_qa_probe`` المقاسة لهذه النصوص أو قائمة cmap
    كاملة)؛ ``texts`` الأسطر الدقيقة المراد ضبطها. كل
    عنقود أساس+علامة يذهب لأول خط يغطي كل نقاط ترميزه؛
    عنقود لا يغطيه أي خط كاملًا توفو. يعيد المقاطع لكل
    نص، وحمل كل خط، والتوفو، وحصة البدائل، وهاش sha256.
    المدخل الفاسد يرفع ``ValueError``."""
    stack = _normalise_stack(fonts)
    if not isinstance(texts, list) or not texts:
        raise ValueError("texts must be a non-empty list")
    lines = []
    tofu = set()
    per_font = [{"family": f["family"], "clusters": 0,
                 "chars": 0, "codepoints": set(),
                 "arabic_clusters": 0, "mark_clusters": 0}
                for f in stack]
    total_clusters = 0
    total_chars = 0
    fallback_chars = 0
    for text in texts:
        if not isinstance(text, str):
            raise ValueError("each text must be a string")
        runs = []
        for cluster in _clusters(text):
            if all(ord(c) < 0x20 for c in cluster):
                continue
            total_clusters += 1
            total_chars += len(cluster)
            cps = [ord(c) for c in cluster]
            chosen = None
            for idx, font in enumerate(stack):
                if all(cp in font["present"] for cp in cps):
                    chosen = idx
                    break
            if chosen is None:
                tofu.update(cps)
                chosen = -1
            else:
                load = per_font[chosen]
                load["clusters"] += 1
                load["chars"] += len(cluster)
                load["codepoints"].update(cps)
                if any(_is_arabic(cp) for cp in cps):
                    load["arabic_clusters"] += 1
                if any(_is_mark(cp) for cp in cps):
                    load["mark_clusters"] += 1
                if chosen > 0:
                    fallback_chars += len(cluster)
            if runs and runs[-1]["font"] == chosen:
                runs[-1]["text"] += cluster
                runs[-1]["clusters"] += 1
            else:
                runs.append({"font": chosen, "text": cluster,
                             "clusters": 1})
        lines.append({"text": text, "runs": runs})
    required = font_qa_required(texts)
    covered = [cp for cp in required if cp not in tofu]
    measured = {
        "status": "completed",
        "families": [f["family"] for f in stack],
        "lines": lines,
        "required": len(required),
        "covered": len(covered),
        "tofu": ["U+%04X" % cp for cp in sorted(tofu)],
        "total_clusters": total_clusters,
        "total_chars": total_chars,
        "fallback_chars": fallback_chars,
        "fallback_ratio": round(
            fallback_chars / total_chars, 6)
        if total_chars else 0.0,
        "max_runs": max((len(l["runs"]) for l in lines),
                        default=0),
        "per_font": [{
            "family": load["family"],
            "clusters": load["clusters"],
            "chars": load["chars"],
            "codepoints": sorted(load["codepoints"]),
            "arabic_clusters": load["arabic_clusters"],
            "mark_clusters": load["mark_clusters"],
        } for load in per_font],
        "unused_fonts": [load["family"] for load in per_font
                         if load["clusters"] == 0],
    }
    canonical = json.dumps(
        {k: measured[k] for k in
         ("families", "lines", "tofu", "per_font")},
        ensure_ascii=False, sort_keys=True)
    measured["sha256"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    return measured


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    fonts = source.get("fonts")
    fonts = fonts if isinstance(fonts, list) else []
    texts = source.get("texts")
    texts = texts if isinstance(texts, list) else []
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    complete = True
    try:
        derived = font_stack_resolve(fonts, texts)
    except (ValueError, TypeError):
        derived = None
    facts = {
        "families": derived["families"] if derived else [],
        "required": derived["required"] if derived else 0,
        "covered": derived["covered"] if derived else 0,
        "tofu": derived["tofu"] if derived else [],
        "fallback_ratio": derived["fallback_ratio"]
        if derived else None,
        "fallback_chars": derived["fallback_chars"]
        if derived else 0,
        "total_chars": derived["total_chars"]
        if derived else 0,
        "max_runs": derived["max_runs"] if derived else 0,
        "unused_fonts": derived["unused_fonts"]
        if derived else [],
        "per_font": [{
            "family": load["family"],
            "clusters": load["clusters"],
            "chars": load["chars"],
        } for load in derived["per_font"]] if derived else [],
        "sha256": derived["sha256"] if derived else None,
    }
    if not str(film.get("name", "") or "").strip():
        add("fontstack-film-unnamed", "error",
            "the film is not named", "declare film.name",
            "declared")
        complete = False
    if not fonts:
        add("fontstack-stack-undeclared", "error",
            "no ordered font stack declared",
            "declare source.fonts in fallback order",
            "declared")
        complete = False
    if not texts or not font_qa_required(
            [t for t in texts if isinstance(t, str)]):
        add("fontstack-no-texts", "error",
            "no texts declared to set",
            "declare the exact dua/lyric texts", "declared")
        complete = False
    if fonts and texts and derived is None:
        add("fontstack-stack-invalid", "error",
            "the declared stack does not resolve",
            "each font needs family + present codepoints",
            "declared")
        complete = False
    if derived is not None:
        if derived["tofu"]:
            add("fontstack-tofu", "error",
                "%d codepoint(s) no font covers: %s"
                % (len(derived["tofu"]),
                   ", ".join(derived["tofu"][:8])),
                "add a fallback font covering them, or "
                "change the words", "coverage")
        # سلامة العناقيد بنيوية في الحلّال؛ احكم على المقاطع
        # المُسلَّمة أيضًا حتى لا يُهرَّب عنقود مفصول يدويًا.
        shipped = measured.get("lines")
        split = 0
        if isinstance(shipped, list):
            for line in shipped:
                if not isinstance(line, dict):
                    continue
                for run in line.get("runs") or []:
                    if not isinstance(run, dict):
                        continue
                    text = str(run.get("text", "") or "")
                    if text and _is_mark(ord(text[0])):
                        split += 1
        if split:
            add("fontstack-cluster-split", "error",
                "%d shipped run(s) start with a mark: a "
                "base+mark cluster was split across fonts"
                % split,
                "resolve clusters whole, never per character",
                "clusters")
        for font, load in zip(fonts, derived["per_font"]):
            if not load["arabic_clusters"]:
                continue
            features = {str(f) for f in
                        (font.get("features") or [])} \
                if isinstance(font, dict) else set()
            missing = [f for f in SHAPING_FEATURES
                       if f not in features]
            if missing:
                add("fontstack-shaping-missing", "error",
                    "font %r carries %d Arabic cluster(s) "
                    "without %s: joins will break"
                    % (load["family"],
                       load["arabic_clusters"],
                       ", ".join(missing)),
                    "Arabic runs need init/medi/fina",
                    "shaping")
            if load["mark_clusters"]:
                mark_missing = [
                    f for f in MARK_FEATURES
                    if f not in features]
                if mark_missing:
                    add("fontstack-marks-missing", "error",
                        "font %r carries tashkeel without %s"
                        % (load["family"],
                           ", ".join(mark_missing)),
                        "tashkeel needs mark/mkmk", "shaping")
        ratio = derived["fallback_ratio"]
        if ratio > FONTSTACK_FALLBACK_MAX:
            add("fontstack-fallback-heavy", "error",
                "fallback fonts carry %.1f%% of characters "
                "(max %.0f%%): the display font is not "
                "carrying the words"
                % (ratio * 100, FONTSTACK_FALLBACK_MAX * 100),
                "pick a primary font covering the text",
                "budget")
        elif ratio > FONTSTACK_FALLBACK_WARN:
            add("fontstack-fallback-noticeable", "warning",
                "fallback fonts carry %.1f%% of characters"
                % (ratio * 100),
                "check the mixed setting still reads as one "
                "voice", "budget")
        if derived["unused_fonts"]:
            add("fontstack-unused-font", "warning",
                "font(s) never used: %s"
                % ", ".join(derived["unused_fonts"]),
                "drop dead fonts from the stack", "budget")
        if len(fonts) > FONTSTACK_MAX_FONTS_WARN:
            add("fontstack-stack-deep", "warning",
                "stack is %d fonts deep" % len(fonts),
                "deep stacks hide coverage gaps", "budget")
        if measured.get("lines") != derived["lines"] \
                or measured.get("per_font") != \
                derived["per_font"] \
                or measured.get("tofu") != derived["tofu"]:
            add("fontstack-measured-mismatch", "error",
                "shipped resolution is not the declared "
                "stack+texts resolution",
                "ship font_stack_resolve output verbatim",
                "output")
        if measured.get("sha256") != derived["sha256"]:
            add("fontstack-sha-mismatch", "error",
                "resolution sha256 does not match the "
                "re-derived resolution",
                "pin the resolver sha256", "output")
    status = measured.get("status")
    if status not in FONTSTACK_STATUSES:
        add("fontstack-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("fontstack-output-failed", "error",
            "the font-stack resolve failed",
            "fix the resolve before shipping", "output")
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
                "code": "fontstack-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "fontstack-accept-unknown-code",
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
        raise ValueError("fontstack bundle must be a dict")
    film = bundle.get("film") if isinstance(
        bundle.get("film"), dict) else {}
    source = bundle.get("source") if isinstance(
        bundle.get("source"), dict) else {}
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": {"fonts": source.get("fonts"),
                       "texts": source.get("texts")},
            "measured": dict(bundle.get("measured") or {}),
            "accepted": accepted}


def fontstack_plan(bundle):
    """خطّط بوابة fontstack. ``bundle`` هو ``{"film":
    {"name"}, "source": {"fonts": [...], "texts": [...]},
    "measured": <مخرج font_stack_resolve>, "accepted":
    [...]}``. الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا
    (صفر توفو، عناقيد كاملة، تشكيل محفوظ، بدائل محدودة،
    حل معاد اشتقاقه)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "fontstack", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "fontstack_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "fontstack_verified": verified,
        "facts": facts})
    return normalised


def fontstack_check(plan):
    """تحقق من قاموس :func:`fontstack_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "fontstack":
        raise ValueError("not a fontstack_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "fontstack_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "fontstack_verified": verified,
            "facts": facts,
            "coverage": fontstack_coverage()}


def fontstack_report(plan):
    """نتيجة البوابة + عدّ لكل كود لحلّ مكدّس واحد."""
    result = fontstack_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = fontstack_text(plan)
    return result


def fontstack_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = fontstack_check(plan)
    lines = ["fontstack: %d error(s), %d warning(s), "
             "fontstack_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["fontstack_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def fontstack_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    font_qa_probe تقيس كل خط، font_stack_resolve توزّع
    العناقيد، وهذه البوابة تحكم على التوفو/العناقيد/
    التشكيل/الميزانية؛ تشكيل المقاطع وتصييرها للمُصيِّر."""
    pipeline = [
        ("declared", "covered", "الفيلم والمكدّس المرتّب مُعلنان"),
        ("coverage", "covered", "كل عنقود مغطى، صفر توفو"),
        ("clusters", "covered", "الأساس+العلامة لا ينفصلان"),
        ("shaping", "covered", "المقاطع العربية تحتفظ بالتشكيل"),
        ("budget", "covered", "حصة البدائل محدودة"),
        ("output", "covered", "الحل معاد اشتقاقه والهاش مثبّت"),
        ("render", "new", "تشكيل المقاطع وتصييرها للمُصيِّر"),
    ]
    return {"total": len(FONTSTACK_GUARANTEES),
            "enforced": len(FONTSTACK_GUARANTEES),
            "guarantees": [g[0] for g in FONTSTACK_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {fonts[], texts[], film?} فيُحلّ
    المكدّس هنا (mode: "resolve")؛ خط بلا ``present`` لكن
    بمسار ``path`` يُقاس فعلًا بـ``font_qa_probe`` ضد
    النصوص. بلا قياس وبلا خطوط/نصوص تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("fontstack needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        source = dict(bundle.get("source") or {})
        fonts = bundle.get("fonts", source.get("fonts"))
        texts = bundle.get("texts", source.get("texts"))
        if not isinstance(fonts, list) or not fonts \
                or not isinstance(texts, list) or not texts:
            raise ValueError(
                "fontstack needs measured, or fonts+texts")
        probed = []
        for font in fonts:
            font = dict(font) if isinstance(font, dict) else font
            if isinstance(font, dict) \
                    and not isinstance(font.get("present"),
                                       (list, tuple, set)) \
                    and str(font.get("path") or "").strip():
                probe = font_qa_probe(font["path"], texts)
                font["present"] = probe["present"]
                font.setdefault("features", probe["features"])
                if not str(font.get("family") or "").strip():
                    font["family"] = probe["family"]
            probed.append(font)
        source.setdefault("fonts", probed)
        source.setdefault("texts", texts)
        bundle["source"] = source
        bundle["measured"] = font_stack_resolve(probed, texts)
        mode = "resolve"
    report = fontstack_report(fontstack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "resolve":
        report["lines"] = bundle["measured"]["lines"]
        report["per_font"] = bundle["measured"]["per_font"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مكدّس الخطوط البديلة: حلّ مكدّسًا مرتّبًا ضد نصوص "
        "الفيلم الدقيقة عنقودًا عنقودًا (الأساس+تشكيله لا ينفصلان "
        "أبدًا) واحكم على التوفو وميزات تشكيل كل خط يحمل عربية "
        "وحصة البدائل والخطوط الميتة بهاش مثبّت قبل الشحن",
        "film{name}, source{fonts[], texts[]}, measured? | "
        "fonts[] + texts[], accepted?"),
}
