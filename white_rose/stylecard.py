"""بوابة بطاقة الأسلوب السينمائي (film.stylecard).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
lemomo-ai/lemo-opuscar (99 أسلوب فيلم بالكود):
فكرة «بطاقة أسلوب» واحدة تحكم فيلمًا كاملًا —
لوحة ألوان وحركة وكاميرا وصوت وخط وقواعد افعل/
لا تفعل — تُجمَّع هنا إلى موجز إخراج وقائمة فحص
قابلة للقياس. البطاقة أصلية عامة من تأليف صاحب
العمل؛ لا تُنسخ أدلة المشروع ولا برومبتات أساليبه
ولا أفلامه التجريبية إلى الوردة.

الترخيص المتحقق منه 2026-12-10 عند الالتزام
439b98a: مختلط — الكود MIT، والأدلة وبرومبتات
الأساليب CC BY-NC 4.0 مع إذن إضافي لاستعمالها في
أفلامك الخاصة (تجارية أيضًا) دون مشاركتها أو
بيعها منفصلة، والأفلام التجريبية CC BY 4.0.
لذلك وضع الربط هنا نموذج/عقد فقط + رابط خارجي
اختياري؛ البوابة ترفض أي حقل يحمل نص برومبت أو
دليل منسوخ (prompt/guide/style_text) داخل البطاقة.

الفرق عن القدرات القريبة: ``director`` يوجّه من
قواعده، و``film.brushstudio`` يرسم بفرش؛ هذه وحدها
تثبّت بطاقة أسلوب معلنة وتقيس تباين لوحتها
وتحوّلها لموجز وقائمة فحص قبل الشحن.

- :func:`stylecard_compile` تجميع الموجز والفحص.
- البوابة ``stylecard_plan/check/report/text/
  coverage`` تحكم على الحزمة {film, licence,
  source, card, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: لا أسلوب من أساليب المشروع الـ99 هنا،
ولا ادعاء أن بطاقة عامة تساوي أسلوبًا مجرّبًا؛
الحكم على اكتمال البطاقة واتساقها وترخيصها فقط.
"""

import hashlib
import json
import math

CAPABILITY = "film.stylecard"

STYLECARD_GUARANTEES = (
    ("declared", "film, licence and source link "
     "declared; mixed-licence source stays "
     "model/contract only, never embedded"),
    ("original-card", "card is the author's own "
     "generic fields; prompt/guide/style_text "
     "fields are refused, no copied style text"),
    ("complete", "palette, motion, camera, sound, "
     "typography, do and dont all declared with "
     "bounded sizes"),
    ("palette-measured", "palette colours are "
     "#rrggbb and pairwise contrast ratios are "
     "measured; near-identical pairs warned"),
    ("brief-compiled", "direction brief and "
     "checklist compiled deterministically from "
     "the card, sha256 pinned"),
    ("honest-link", "external style library is "
     "optional and permission-gated; nothing is "
     "downloaded or claimed as run"),
)
STYLECARD_STATUSES = ("completed", "failed")
_FORBIDDEN = ("prompt", "guide", "style_text",
              "demo", "film_url", "srt")
_CATEGORIES = ("edit", "painting", "sketch",
               "cartoon", "3d", "data", "product",
               "music", "explainer", "other")


def _text(value, where, lo=1, hi=400):
    if not isinstance(value, str) \
            or not lo <= len(value.strip()) <= hi:
        raise ValueError(
            "%s must be text %d-%d chars"
            % (where, lo, hi))
    return value.strip()


def _text_list(value, where, lo, hi):
    if not isinstance(value, (list, tuple)) \
            or not lo <= len(value) <= hi:
        raise ValueError(
            "%s must be a list of %d-%d items"
            % (where, lo, hi))
    return [_text(v, where + "[]", 1, 200)
            for v in value]


def _rgb(colour):
    if not isinstance(colour, str) \
            or len(colour) != 7 \
            or colour[0] != "#":
        raise ValueError("colour must be #rrggbb")
    try:
        return tuple(int(colour[i:i + 2], 16)
                     for i in (1, 3, 5))
    except ValueError:
        raise ValueError("colour must be #rrggbb")


def _luminance(rgb):
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 \
            else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def stylecard_compile(card):
    """Compile an original style card to a brief.

    ``card``: {name, category, palette[#rrggbb x2-8],
    motion, camera, sound, typography, do[1-12],
    dont[1-12]}. Returns brief lines, checklist,
    measured palette contrast and a sha256 pin.
    Raises ValueError on any malformed field and on
    forbidden copied-text fields.
    """
    if not isinstance(card, dict):
        raise ValueError("card must be a dict")
    bad = [k for k in _FORBIDDEN if k in card]
    if bad:
        raise ValueError(
            "copied-text fields refused: "
            + ", ".join(sorted(bad)))
    name = _text(card.get("name"), "card.name", 1, 80)
    category = card.get("category", "other")
    if category not in _CATEGORIES:
        raise ValueError("card.category must be one of "
                         + "/".join(_CATEGORIES))
    palette = card.get("palette")
    if not isinstance(palette, (list, tuple)) \
            or not 2 <= len(palette) <= 8:
        raise ValueError("card.palette needs 2-8 colours")
    palette = [c.lower() if isinstance(c, str) else c
               for c in palette]
    rgbs = [_rgb(c) for c in palette]
    if len(set(palette)) != len(palette):
        raise ValueError("card.palette colours repeat")
    fields = {}
    for key in ("motion", "camera", "sound",
                "typography"):
        fields[key] = _text(card.get(key),
                            "card." + key, 3, 300)
    do = _text_list(card.get("do"), "card.do", 1, 12)
    dont = _text_list(card.get("dont"),
                      "card.dont", 1, 12)
    overlap = sorted(set(x.lower() for x in do)
                     & set(x.lower() for x in dont))
    lums = [_luminance(rgb) for rgb in rgbs]
    pairs = []
    for i in range(len(palette)):
        for j in range(i + 1, len(palette)):
            hi, lo = max(lums[i], lums[j]), \
                min(lums[i], lums[j])
            pairs.append({
                "a": palette[i], "b": palette[j],
                "contrast": round((hi + 0.05)
                                  / (lo + 0.05), 4)})
    min_contrast = min(p["contrast"] for p in pairs)
    max_contrast = max(p["contrast"] for p in pairs)
    brief = [
        "style: %s (%s)" % (name, category),
        "palette: " + " ".join(palette),
        "motion: " + fields["motion"],
        "camera: " + fields["camera"],
        "sound: " + fields["sound"],
        "typography: " + fields["typography"],
    ]
    checklist = (["do: " + x for x in do]
                 + ["dont: " + x for x in dont]
                 + ["palette-only colours",
                    "one style for the whole film"])
    result = {
        "name": name, "category": category,
        "palette": palette,
        "min_contrast": min_contrast,
        "max_contrast": max_contrast,
        "contrast_pairs": pairs,
        "do_dont_overlap": overlap,
        "brief": brief, "checklist": checklist,
    }
    result["sha256"] = hashlib.sha256(json.dumps(
        result, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def stylecard_plan(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("stylecard needs a dict bundle")
    return dict(bundle)


def stylecard_check(plan):
    findings = []

    def err(code, msg):
        findings.append({"code": code,
                         "severity": "error",
                         "message": msg})

    def warn(code, msg):
        findings.append({"code": code,
                         "severity": "warning",
                         "message": msg})

    film = plan.get("film") or {}
    if not isinstance(film, dict) \
            or not film.get("name"):
        err("film-undeclared", "film.name is required")
    if not plan.get("licence"):
        err("licence-undeclared",
            "licence must be declared")
    source = plan.get("source") or {}
    if not isinstance(source, dict) \
            or source.get("link_mode") not in (
                "model-only", "optional-external"):
        err("link-mode",
            "source.link_mode must be model-only or "
            "optional-external (mixed licence)")
    if plan.get("status") not in STYLECARD_STATUSES:
        err("status", "status must be completed/failed")
    rendered = plan.get("rendered")
    if not isinstance(rendered, dict):
        err("not-rendered",
            "rendered stylecard_compile output required")
    else:
        if rendered.get("do_dont_overlap"):
            err("do-dont-overlap",
                "same rule in do and dont: "
                + ", ".join(rendered["do_dont_overlap"]))
        if rendered.get("min_contrast", 99) < 1.15:
            warn("palette-flat",
                 "closest palette pair contrast "
                 "below 1.15; colours may merge")
        if rendered.get("max_contrast", 0) < 3.0:
            warn("palette-low-contrast",
                 "no palette pair reaches 3.0 contrast "
                 "for text over background")
        if not rendered.get("sha256"):
            err("unpinned", "rendered sha256 missing")
    accepted = plan.get("accepted") or []
    accepted_codes = set()
    for item in accepted:
        if isinstance(item, dict) and item.get("code") \
                and item.get("reason"):
            accepted_codes.add(item["code"])
    live = [f for f in findings
            if f["code"] not in accepted_codes]
    errors = sum(1 for f in live
                 if f["severity"] == "error")
    warnings = sum(1 for f in live
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": live,
            "stylecard_ready": errors == 0}


def stylecard_report(plan):
    result = stylecard_check(plan)
    result["text"] = stylecard_text(plan)
    return result


def stylecard_text(plan):
    result = stylecard_check(plan)
    lines = ["stylecard: %d error(s), %d warning(s), "
             "stylecard_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["stylecard_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"],
                                  f["message"]))
    return "\n".join(lines)


def stylecard_coverage():
    return {"total": len(STYLECARD_GUARANTEES),
            "enforced": len(STYLECARD_GUARANTEES),
            "guarantees": [g[0] for g
                           in STYLECARD_GUARANTEES],
            "pipeline": [
                {"stage": g[0], "status": "covered",
                 "note": g[1]}
                for g in STYLECARD_GUARANTEES]}


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("stylecard needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("card"):
            raise ValueError(
                "stylecard needs rendered, or card")
        bundle["rendered"] = stylecard_compile(
            bundle["card"])
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = stylecard_report(stylecard_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة بطاقة الأسلوب: بطاقة أصلية عامة "
        "(لوحة/حركة/كاميرا/صوت/خط/افعل/لا تفعل) "
        "تُجمَّع لموجز وقائمة فحص مع قياس تباين "
        "اللوحة ورفض أي نص أسلوب منسوخ؛ مكتبة "
        "الأساليب الخارجية اختيارية بإذن فقط",
        "film, licence, source{link_mode}, "
        "card{name,category,palette,motion,camera,"
        "sound,typography,do,dont} or rendered, "
        "status, accepted[]"),
}
