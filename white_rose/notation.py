"""بوابة أمانة التدوين الصوتي (film.notation).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``notation`` في القلم الحي (هبطت على main بعد ``ed9172c``
حتى ``978196f``): مسار فونيمات يغادر الإنتاج بتدوين آخر —
عربي مشكول إلى Buckwalter، أو IPA إلى X-SAMPA، أو عربي إلى
IPA — والتحويل الصامت الفاسد أخطر من تحويل مرفوض. هنا
رسم تحويل معلن من الصفر: ``arabic`` <-> ``buckwalter``
(جدول حروف يشمل الحركات والشدة)، و``ipa`` <-> ``xsampa``
(مخزون فونيمات عربية، أطول رمز أولًا، وʕ تختلف عن ʔ ولا
تنهار إليها)، و``arabic`` -> ``ipa`` عبر ``phoneme_timing``
المحلي وهو خاسر بصراحة (أمانة 0.9). المسار أعلى أمانة
وأقصر، والرموز المجهولة تمر كما هي مُدرجة لا مخترعة وتسحب
الأمانة، والمسارات القابلة للعكس تُختبر ذهابًا وإيابًا
حرفيًا، ولا مسار من ``ipa`` إلى ``arabic`` أبدًا — الأصوات
لا تخترع إملاءً — وهاش sha256 يثبّت التحويل. الفكرة
والعتبات مدروسة من مرجع القلم (نموذج scriptconv عنده
نموذج فقط بلا كود منسوخ)؛ الكود والجداول هنا من الصفر
بمكتبة قياسية فقط، بلا استيراد من القلم وبلا نسخ حرفي.

الفرق عن القدرات القريبة: ``film.phoneme_timing`` تنتج
الصورة المنطوقة الموقّتة، و``film.codeswitch`` تحكم على
مواضع تبديل اللغة، و``text.arabic_fold`` تطوي للبحث. هذه
تحكم على مغادرة المسار بتدوين آخر: هل التحويل أمين،
وما الذي ضاع، وهل يعود حرفيًا.

- :func:`notation_convert` التحويل نفسه: مخرج + مسار +
  حواف (أمانة/مُحوَّل/مجهول لكل حافة) + مجهولات مدرجة +
  أمانة كلية + خسارة/عكس + ذهاب وإياب + ``sha256``.
- البوابة ``notation_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, text, source_notation,
  target_notation, dialect, measured, status, accepted}
  بست ضمانات: إعلان، تحويل معاد اشتقاقه، مجهول مدرج لا
  مخترع، أمانة مقاسة بأرضية 0.85 وتحذير خسارة، ذهاب
  وإياب حرفي للمسارات العكسية، ومخرج بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``notation_verified`` وبالتالي الجاهزية،
  حتى لو أُعفي.

حد صريح: الجداول مخزون عربي معلن لا كل IPA/X-SAMPA في
العالم؛ ما خارجه مجهول مدرج يوقف الشحن حتى يُوسَّع
الجدول بوعي، ولا يُخمَّن تحويله أبدًا.
"""

import hashlib
import heapq
import json

from .phoneme_timing import PHONEME_DIALECTS, arabic_phoneme_timing

CAPABILITY = "film.notation"

NOTATION_GUARANTEES = (
    ("declared", "الفيلم والمصدر والنص والتدوينان معلنة"),
    ("converted", "مسار الرسم معاد اشتقاقه"),
    ("unknown", "المجهول مدرج لا مخترع أبدًا"),
    ("fidelity", "الخسارة مقاسة والأرضية محفوظة"),
    ("roundtrip", "المسارات العكسية تعود حرفيًا"),
    ("output", "التحويل معاد اشتقاقه والهاش مثبّت"),
)
NOTATION_STATUSES = ("completed", "failed")
NOTATION_FIDELITY_FLOOR = 0.85
NOTATION_ARABIC_IPA_FIDELITY = 0.9
NOTATIONS = ("arabic", "buckwalter", "ipa", "xsampa")
_NOTATION_ALIASES = {
    "arabic": "arabic", "ar": "arabic", "عربي": "arabic",
    "buckwalter": "buckwalter", "bw": "buckwalter",
    "ipa": "ipa", "xsampa": "xsampa", "x-sampa": "xsampa",
    "x_sampa": "xsampa",
}

# جدول Buckwalter القياسي (حروف + حركات + شدة + سكون).
_ARABIC_BUCKWALTER = {
    "ء": "'", "آ": "|", "أ": ">", "ؤ": "&", "إ": "<",
    "ئ": "}", "ا": "A", "ب": "b", "ة": "p", "ت": "t",
    "ث": "v", "ج": "j", "ح": "H", "خ": "x", "د": "d",
    "ذ": "*", "ر": "r", "ز": "z", "س": "s", "ش": "$",
    "ص": "S", "ض": "D", "ط": "T", "ظ": "Z", "ع": "E",
    "غ": "g", "ف": "f", "ق": "q", "ك": "k", "ل": "l",
    "م": "m", "ن": "n", "ه": "h", "و": "w", "ى": "Y",
    "ي": "y", "ً": "F", "ٌ": "N", "ٍ": "K", "َ": "a",
    "ُ": "u", "ِ": "i", "ّ": "~", "ْ": "o", "ٰ": "`",
    "ٱ": "{", "ـ": "_",
}
# مخزون IPA العربي إلى X-SAMPA؛ ʕ وʔ رمزان مختلفان دائمًا.
_IPA_XSAMPA = {
    "ʔ": "?", "ʕ": "?\\", "ħ": "X\\", "x": "x", "ɣ": "G",
    "θ": "T", "ð": "D", "ʃ": "S", "ʒ": "Z", "sˤ": "s_?\\",
    "dˤ": "d_?\\", "tˤ": "t_?\\", "ðˤ": "D_?\\",
    "q": "q", "b": "b", "t": "t", "d": "d", "k": "k",
    "m": "m", "n": "n", "r": "r", "f": "f", "s": "s",
    "z": "z", "l": "l", "w": "w", "j": "j", "h": "h",
    "g": "g", "p": "p", "v": "v", "a": "a", "i": "i",
    "u": "u", "e": "e", "o": "o", "ə": "@", "ː": ":",
    "ˈ": '"', "ˌ": "%", "ɑ": "A", "ɪ": "I", "ʊ": "U",
    "æ": "{", "ʌ": "V", "ɔ": "O", "ɛ": "E", "ɾ": "4",
    "ŋ": "N",
}
_PASS = set(" \t\n.,!?؟،؛()«»-–—/0123456789")


def _reverse(table):
    return {value: key for key, value in table.items()}


# (من، إلى) -> (جدول أو None للفونيمات، أمانة، قابل للعكس)
_EDGES = {
    ("arabic", "buckwalter"): (_ARABIC_BUCKWALTER, 1.0, True),
    ("buckwalter", "arabic"): (_reverse(_ARABIC_BUCKWALTER),
                               1.0, True),
    ("ipa", "xsampa"): (_IPA_XSAMPA, 1.0, True),
    ("xsampa", "ipa"): (_reverse(_IPA_XSAMPA), 1.0, True),
    ("arabic", "ipa"): (None, NOTATION_ARABIC_IPA_FIDELITY,
                        False),
}


def _notation(name):
    return _NOTATION_ALIASES.get(
        str(name or "").strip().lower())


def _path(source, target):
    """أعلى مسار أمانة، والأقصر عند التعادل؛ None بلا مسار."""
    if source == target:
        return [source]
    # (-أمانة, حواف, مسار) — heapq يختار الأفضل أولًا.
    queue = [(-1.0, 0, (source,))]
    seen = {source: (1.0, 0)}
    while queue:
        neg, hops, route = heapq.heappop(queue)
        node = route[-1]
        if node == target:
            return list(route)
        for (frm, to), (_, fidelity, _) in _EDGES.items():
            if frm != node or to in route:
                continue
            score = -neg * fidelity
            best = seen.get(to)
            if best is None or score > best[0] \
                    or (score == best[0]
                        and hops + 1 < best[1]):
                seen[to] = (score, hops + 1)
                heapq.heappush(
                    queue, (-score, hops + 1, route + (to,)))
    return None


def _table_convert(text, table, edge):
    """حوّل بأطول رمز أولًا؛ المجهول يمر مدرجًا لا مخترعًا."""
    keys = sorted(table, key=len, reverse=True)
    out, unknown, mapped, i = [], [], 0, 0
    while i < len(text):
        hit = next((k for k in keys
                    if text.startswith(k, i)), None)
        if hit is not None:
            out.append(table[hit])
            mapped += 1
            i += len(hit)
        elif text[i] in _PASS:
            out.append(text[i])
            i += 1
        else:
            unknown.append({"token": text[i], "at": i,
                            "edge": edge})
            out.append(text[i])
            i += 1
    return "".join(out), mapped, unknown


def _edge_convert(text, frm, to, dialect):
    table, fidelity, reversible = _EDGES[(frm, to)]
    edge = "%s->%s" % (frm, to)
    if table is None:  # arabic -> ipa بالصورة المنطوقة
        timed = arabic_phoneme_timing(text, dialect=dialect)
        unknown = []
        for token in timed["unknown"]:
            unknown.append({
                "token": token,
                "at": text.find(token),
                "edge": edge})
        return timed["said"], timed["letters"], unknown, \
            fidelity, reversible
    output, mapped, unknown = _table_convert(text, table, edge)
    return output, mapped, unknown, fidelity, reversible


def notation_convert(text, source, target, dialect="msa"):
    """حوّل نصًا بين تدوينين على الرسم المعلن.

    ``source``/``target`` من ``NOTATIONS`` (أسماء بديلة
    مقبولة) و``dialect`` لهجة ``phoneme_timing`` لحافة
    arabic->ipa. النص الفارغ أو التدوين المجهول أو اللهجة
    المجهولة أو غياب مسار أمين (ipa->arabic مثلًا) ترفع
    بدل التخمين. يعيد المخرج والمسار والحواف والمجهولات
    والأمانة والخسارة/العكس والذهاب والإياب وهاشًا مثبّتًا؛
    المجهول يمر كما هو مدرجًا ويسحب الأمانة."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")
    src, tgt = _notation(source), _notation(target)
    if src is None or tgt is None:
        raise ValueError(
            "source/target must be one of %s"
            % (", ".join(NOTATIONS)))
    conv = PHONEME_DIALECTS.get(
        str(dialect or "msa").strip().lower())
    if conv is None:
        raise ValueError("dialect must be msa or egyptian")
    route = _path(src, tgt)
    if route is None:
        raise ValueError(
            "no honest notation path %s->%s: sounds never "
            "invent spelling" % (src, tgt))
    current, edges, unknown = text, [], []
    mapped_total = 0
    fidelity = 1.0
    reversible = True
    for frm, to in zip(route, route[1:]):
        current, mapped, missed, edge_fidelity, edge_rev = \
            _edge_convert(current, frm, to, conv)
        edges.append({"from": frm, "to": to,
                      "fidelity": edge_fidelity,
                      "mapped": mapped,
                      "unknown": len(missed)})
        unknown.extend(missed)
        mapped_total += mapped
        fidelity *= edge_fidelity
        reversible = reversible and edge_rev
    if not edges:
        mapped_total = sum(1 for c in text if c not in _PASS)
    if unknown:
        fidelity *= mapped_total / (mapped_total + len(unknown)) \
            if mapped_total else 0.0
    fidelity = round(fidelity, 6)
    roundtrip = None
    if reversible:
        back = current
        for frm, to in zip(reversed(route[1:]),
                           reversed(route[:-1])):
            back, _, _, _, _ = _edge_convert(
                back, frm, to, conv)
        diff = sum(1 for a, b in zip(back, text) if a != b) \
            + abs(len(back) - len(text))
        roundtrip = {"exact": back == text, "back": back,
                     "diff_chars": diff}
    measured = {
        "status": "completed",
        "input": text,
        "output": current,
        "source": src,
        "target": tgt,
        "dialect": conv,
        "path": route,
        "edges": edges,
        "unknown": unknown,
        "unknown_count": len(unknown),
        "fidelity": fidelity,
        "lossless": fidelity == 1.0,
        "reversible": reversible,
        "roundtrip": roundtrip,
    }
    canon = {k: measured[k] for k in (
        "input", "output", "source", "target", "dialect",
        "path", "unknown", "fidelity")}
    measured["sha256"] = hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()
    return measured


def _declared(bundle):
    """استخرج (label, text, src, tgt, dialect) من الحزمة؛
    التدوينان بأسماء بديلة، ويرجع لقياس الحزمة عند غيابهما."""
    if not isinstance(bundle, dict):
        return None, None, None, None, None
    source = bundle.get("source")
    if isinstance(source, dict):
        label = source.get("label") or source.get("name")
        text = bundle.get("text", source.get("text"))
    else:
        label, text = source, bundle.get("text")
    measured = bundle.get("measured")
    measured = measured if isinstance(measured, dict) else {}

    def pick(*names):
        for name in names:
            if bundle.get(name) is not None:
                return bundle[name]
        return None

    src = pick("source_notation", "from_notation", "from",
               "notation_from")
    tgt = pick("target_notation", "to_notation", "to",
               "notation_to")
    if src is None:
        src = measured.get("source")
    if tgt is None:
        tgt = measured.get("target")
    dialect = bundle.get("dialect", measured.get("dialect"))
    return label, text, src, tgt, dialect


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
    label, text, src_raw, tgt_raw, dialect = _declared(bundle)
    src, tgt = _notation(src_raw), _notation(tgt_raw)
    dialect = str(dialect or "msa").strip()
    conv = PHONEME_DIALECTS.get(dialect.lower())
    complete = True
    derived = None
    no_path = False
    if isinstance(text, str) and text.strip() \
            and src and tgt and conv is not None:
        try:
            derived = notation_convert(
                text, src, tgt, dialect=conv)
        except ValueError:
            no_path = _path(src, tgt) is None
            derived = None
    facts = {
        "path": derived["path"] if derived else [],
        "fidelity": derived["fidelity"] if derived else None,
        "lossless": derived["lossless"] if derived else False,
        "unknown_count": derived["unknown_count"]
        if derived else 0,
        "reversible": derived["reversible"]
        if derived else False,
        "roundtrip_exact": bool(
            derived and derived["roundtrip"]
            and derived["roundtrip"]["exact"]),
        "output": derived["output"] if derived else None,
        "sha256": measured.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("notation-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(label or "").strip():
        add("notation-source-undeclared", "error",
            "track source not declared",
            "declare source (phoneme track)", "declared")
        complete = False
    if not isinstance(text, str) or not text.strip():
        add("notation-text-undeclared", "error",
            "no exact text declared", "declare text verbatim",
            "declared")
        complete = False
    if src_raw is None or tgt_raw is None:
        add("notation-notation-undeclared", "error",
            "source/target notations not declared",
            "declare source_notation and target_notation",
            "declared")
        complete = False
    elif src is None or tgt is None:
        add("notation-notation-unknown", "error",
            "notation %r/%r is not on the declared graph"
            % (src_raw, tgt_raw),
            "declare arabic/buckwalter/ipa/xsampa", "declared")
        complete = False
    if conv is None:
        add("notation-dialect-unknown", "error",
            "dialect %r declared but arabic->ipa speaks "
            "only MSA and Egyptian Arabic" % dialect,
            "declare msa/egyptian, or another front end",
            "declared")
        complete = False
    if no_path:
        add("notation-no-path", "error",
            "no honest notation path %s->%s: sounds never "
            "invent spelling" % (src, tgt),
            "ship the track in a notation it can reach",
            "declared")
        complete = False
    elif text and src and tgt and conv is not None \
            and derived is None:
        add("notation-text-invalid", "error",
            "the declared text does not convert",
            "check text and notations", "declared")
        complete = False
    if derived is not None:
        if any(measured.get(k) != derived[k] for k in (
                "output", "path", "edges", "unknown",
                "unknown_count", "fidelity", "reversible",
                "roundtrip")):
            add("notation-measured-mismatch", "error",
                "shipped conversion is not the declared "
                "text's conversion",
                "ship notation_convert(...) verbatim",
                "converted")
        if derived["unknown"]:
            tokens = []
            for item in derived["unknown"]:
                if item["token"] not in tokens:
                    tokens.append(item["token"])
            table = derived["unknown"][0]["edge"].split(
                "->")[0]
            add("notation-unknown-tokens", "error",
                "%d token(s) not in the %s table: %s"
                % (derived["unknown_count"], table,
                   ", ".join(tokens)),
                "extend the table or fix the track; never "
                "ship invented conversions", "unknown")
        route = "->".join(derived["path"])
        if derived["fidelity"] < NOTATION_FIDELITY_FLOOR:
            add("notation-fidelity-low", "error",
                "fidelity %.3f is below the %.2f floor: %s"
                % (derived["fidelity"],
                   NOTATION_FIDELITY_FLOOR, route),
                "fix the track or choose a lossless route",
                "fidelity")
        if derived["fidelity"] < 1.0:
            add("notation-lossy", "warning",
                "lossy conversion (fidelity %.3f): %s"
                % (derived["fidelity"], route),
                "ship only where the loss is accepted",
                "fidelity")
        if measured.get("lossless") and not derived["lossless"]:
            add("notation-lossless-claim", "error",
                "shipped as lossless but the route loses "
                "information", "label the conversion lossy",
                "fidelity")
        if derived["reversible"] and not (
                derived["roundtrip"]
                and derived["roundtrip"]["exact"]):
            add("notation-roundtrip-broken", "error",
                "reversible route does not round-trip exact",
                "fix the table before shipping", "roundtrip")
        if measured.get("sha256") != derived["sha256"]:
            add("notation-sha-mismatch", "error",
                "sha256 does not pin text+conversion",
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
        if status not in NOTATION_STATUSES:
            add("notation-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("notation-output-failed", "error",
                "the notation conversion failed",
                "fix the conversion before shipping",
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
                "code": "notation-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "notation-accept-unknown-code",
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
        raise ValueError("notation bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    label, text, src, tgt, dialect = _declared(bundle)
    measured = dict(bundle.get("measured") or {})
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": label,
            "text": text,
            "source_notation": src,
            "target_notation": tgt,
            "dialect": dialect,
            "status": bundle.get("status",
                                 measured.get("status")),
            "measured": measured,
            "accepted": accepted}


def notation_plan(bundle):
    """خطّط بوابة notation. ``bundle`` هو ``{"film":
    {"name"}, "source": <label>, "text", "source_notation",
    "target_notation", "dialect", "measured": <مخرج
    notation_convert>, "status", "accepted": [...]}``.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا (تحويل
    ومجهول وأمانة وذهاب وإياب وهاش معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "notation", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "notation_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "notation_verified": verified,
        "facts": facts})
    return normalised


def notation_check(plan):
    """تحقق من قاموس :func:`notation_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "notation":
        raise ValueError("not a notation_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "notation_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "notation_verified": verified,
            "facts": facts,
            "coverage": notation_coverage()}


def notation_report(plan):
    """نتيجة البوابة + عدّ لكل كود لتحويل واحد."""
    result = notation_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = notation_text(plan)
    return result


def notation_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = notation_check(plan)
    lines = ["notation: %d error(s), %d warning(s), "
             "notation_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["notation_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def notation_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    notation_convert تحوّل على الرسم، وهذه البوابة تحكم
    على المجهول والأمانة والذهاب والإياب؛ توسيع الجداول
    لمخزونات أخرى يبقى قرارًا واعيًا لا تخمينًا."""
    pipeline = [
        ("declared", "covered",
         "film, source, text, notations"),
        ("converted", "covered", "graph path re-derived"),
        ("unknown", "covered", "listed, never invented"),
        ("fidelity", "covered",
         "lossy measured, floor held"),
        ("roundtrip", "covered", "reversible routes exact"),
        ("output", "covered", "conversion re-derived, sha"),
    ]
    return {"total": len(NOTATION_GUARANTEES),
            "enforced": len(NOTATION_GUARANTEES),
            "guarantees": [g[0] for g in NOTATION_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {text, source_notation, target_notation,
    dialect?, film, source} فيُحوَّل هنا (mode: "convert")؛
    بلا قياس وبلا نص تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("notation needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        label, text, src, tgt, dialect = _declared(bundle)
        if text is None or src is None or tgt is None:
            raise ValueError(
                "notation needs measured, or text + "
                "source_notation + target_notation")
        bundle["measured"] = notation_convert(
            text, src, tgt, dialect=dialect or "msa")
        bundle.setdefault("source_notation", src)
        bundle.setdefault("target_notation", tgt)
        bundle.setdefault("status",
                          bundle["measured"]["status"])
        mode = "convert"
    report = notation_report(notation_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "convert":
        report["measured"] = bundle["measured"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة أمانة التدوين الصوتي: حوّل مسارًا بين العربي "
        "المشكول وBuckwalter وIPA وX-SAMPA على رسم معلن "
        "بأعلى أمانة، والمجهول مدرج لا مخترع ويسحب الأمانة، "
        "والمسارات العكسية تعود حرفيًا، ولا مسار من IPA إلى "
        "العربي لأن الأصوات لا تخترع إملاءً، بهاش مثبّت — "
        "بخلاف phoneme_timing التي تنتج الصورة المنطوقة، "
        "هذه تحكم على مغادرة المسار بتدوين آخر",
        "film{name}, source, text, source_notation, "
        "target_notation, dialect?, measured? | text + "
        "source_notation + target_notation + dialect?, "
        "accepted?"),
}
